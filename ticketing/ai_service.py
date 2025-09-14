"""
AI Resolution Service for automatic ticket resolution
"""
import time
import json
from typing import Dict, Any, Optional
from openai import AsyncOpenAI
from sqlalchemy.ext.asyncio import AsyncSession
from .models import Ticket, AIResolutionAttempt, TicketStatus, ResolutionMethod
from .schemas import TicketResponse
import os
from dotenv import load_dotenv

load_dotenv()

class AIResolutionService:
    def __init__(self):
        self.client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.model = "gpt-4o-mini"  # Using GPT-4o-mini for cost efficiency
        self.confidence_threshold = 0.7  # Minimum confidence to auto-resolve
        
    async def attempt_resolution(self, db: AsyncSession, ticket: Ticket) -> Dict[str, Any]:
        """
        Attempt to resolve a ticket using AI
        Returns resolution result with confidence score
        """
        start_time = time.time()
        
        try:
            # Create AI prompt based on ticket details
            prompt = self._create_resolution_prompt(ticket)
            
            # Get AI response
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": self._get_system_prompt()
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.3,
                max_tokens=1000
            )
            
            processing_time = time.time() - start_time
            ai_response = response.choices[0].message.content
            
            # Parse AI response to extract resolution and confidence
            resolution_data = self._parse_ai_response(ai_response)
            
            # Record the AI attempt
            ai_attempt = AIResolutionAttempt(
                ticket_id=ticket.id,
                ai_model=self.model,
                prompt_used=prompt,
                ai_response=ai_response,
                confidence_score=resolution_data["confidence"],
                processing_time=processing_time,
                was_successful=resolution_data["confidence"] >= self.confidence_threshold,
                failure_reason=None if resolution_data["confidence"] >= self.confidence_threshold else "Low confidence score"
            )
            db.add(ai_attempt)
            
            # Update ticket if confidence is high enough
            if resolution_data["confidence"] >= self.confidence_threshold:
                ticket.status = TicketStatus.AI_RESOLVED
                ticket.resolution_method = ResolutionMethod.AI_AUTOMATED
                ticket.resolution_details = resolution_data["resolution"]
                ticket.ai_confidence_score = resolution_data["confidence"]
                ticket.ai_processing_time = processing_time
                
                success = True
            else:
                # Escalate to human if AI is not confident
                ticket.status = TicketStatus.ESCALATED
                success = False
            
            await db.commit()
            
            return {
                "success": success,
                "confidence": resolution_data["confidence"],
                "resolution": resolution_data["resolution"],
                "processing_time": processing_time,
                "escalated": not success
            }
            
        except Exception as e:
            processing_time = time.time() - start_time
            
            # Record failed attempt
            ai_attempt = AIResolutionAttempt(
                ticket_id=ticket.id,
                ai_model=self.model,
                prompt_used=prompt if 'prompt' in locals() else "Error creating prompt",
                ai_response=f"Error: {str(e)}",
                confidence_score=0.0,
                processing_time=processing_time,
                was_successful=False,
                failure_reason=str(e)
            )
            db.add(ai_attempt)
            
            # Escalate ticket due to AI failure
            ticket.status = TicketStatus.ESCALATED
            await db.commit()
            
            return {
                "success": False,
                "confidence": 0.0,
                "resolution": f"AI processing failed: {str(e)}",
                "processing_time": processing_time,
                "escalated": True,
                "error": str(e)
            }
    
    def _get_system_prompt(self) -> str:
        """Get the system prompt for AI resolution"""
        return """You are an AI customer support agent designed to resolve tickets automatically. 
        
Your task is to analyze the ticket and provide a resolution along with a confidence score.

Response format (JSON):
{
    "resolution": "Detailed step-by-step resolution or explanation",
    "confidence": 0.85,
    "reasoning": "Why you chose this resolution and confidence level"
}

Guidelines:
- Confidence score should be between 0.0 and 1.0
- Only provide high confidence (0.7+) for issues you can definitively resolve
- For technical issues, provide specific troubleshooting steps
- For account/billing issues, provide clear instructions or escalation paths
- For feature requests, acknowledge and explain the process
- For unclear issues, ask clarifying questions and suggest lower confidence

Common resolvable issues (high confidence):
- Password resets
- Basic account questions
- Common technical problems with known solutions
- FAQ-type questions
- Simple billing inquiries

Issues requiring human intervention (low confidence):
- Complex technical problems
- Billing disputes
- Account security concerns
- Feature requests requiring approval
- Complaints requiring personal attention"""
    
    def _create_resolution_prompt(self, ticket: Ticket) -> str:
        """Create a resolution prompt for the specific ticket"""
        return f"""
Ticket Details:
- ID: {ticket.ticket_number}
- Title: {ticket.title}
- Description: {ticket.description}
- Issue Type: {ticket.issue_type.value}
- Priority: {ticket.priority.value}
- Created: {ticket.created_at}

Please analyze this ticket and provide a resolution with confidence score.
Focus on providing actionable steps that would resolve the customer's issue.
"""
    
    def _parse_ai_response(self, response: str) -> Dict[str, Any]:
        """Parse AI response to extract resolution and confidence"""
        try:
            # Try to parse as JSON first
            data = json.loads(response)
            return {
                "resolution": data.get("resolution", response),
                "confidence": float(data.get("confidence", 0.5)),
                "reasoning": data.get("reasoning", "")
            }
        except (json.JSONDecodeError, ValueError):
            # Fallback: extract confidence from text or use default
            confidence = 0.5
            
            # Look for confidence indicators in the text
            response_lower = response.lower()
            if any(phrase in response_lower for phrase in ["i'm confident", "definitely", "clearly", "obviously"]):
                confidence = 0.8
            elif any(phrase in response_lower for phrase in ["might", "possibly", "unclear", "not sure"]):
                confidence = 0.3
            elif any(phrase in response_lower for phrase in ["likely", "probably", "should"]):
                confidence = 0.6
            
            return {
                "resolution": response,
                "confidence": confidence,
                "reasoning": "Parsed from text response"
            }
    
    async def get_resolution_suggestions(self, ticket: Ticket) -> Dict[str, Any]:
        """Get resolution suggestions without actually resolving the ticket"""
        try:
            prompt = f"""
Analyze this ticket and provide resolution suggestions:

{self._create_resolution_prompt(ticket)}

Provide 3 different resolution approaches with confidence levels for each.
Format as JSON with suggestions array.
"""
            
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a support ticket analyzer. Provide resolution suggestions in JSON format."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.5,
                max_tokens=800
            )
            
            return {"suggestions": response.choices[0].message.content}
            
        except Exception as e:
            return {"error": str(e), "suggestions": "Unable to generate suggestions"}

# Global AI service instance
ai_service = AIResolutionService()