import openai
import os
from typing import Dict, Any
from dotenv import load_dotenv
import json

load_dotenv()

class AIResolver:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.model = os.getenv("AI_MODEL", "gpt-4")
        if self.api_key:
            openai.api_key = self.api_key
        
    async def resolve_ticket(self, title: str, description: str, issue_type: str) -> Dict[str, Any]:
        """
        Attempt to resolve a ticket using AI
        Returns a dictionary with success status and solution or reason for failure
        """
        if not self.api_key:
            return {
                "success": False,
                "reason": "OpenAI API key not configured",
                "confidence": 0.0
            }
        
        try:
            # Create a prompt for the AI
            prompt = self._create_resolution_prompt(title, description, issue_type)
            
            # Call OpenAI API
            client = openai.OpenAI(api_key=self.api_key)
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self._get_system_prompt()},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=1000
            )
            
            # Parse the response
            result = self._parse_ai_response(response.choices[0].message.content)
            return result
            
        except Exception as e:
            return {
                "success": False,
                "reason": f"AI processing error: {str(e)}",
                "confidence": 0.0
            }
    
    def _get_system_prompt(self) -> str:
        return """You are an AI ticket resolution assistant. Your task is to analyze support tickets and provide solutions.
        
        For each ticket, you should:
        1. Determine if you can provide a clear, actionable solution
        2. Assess your confidence level (0-1) in the solution
        3. If confidence is above 0.7, provide a detailed solution
        4. If confidence is below 0.7, explain why human intervention is needed
        
        Respond in JSON format with the following structure:
        {
            "can_resolve": true/false,
            "confidence": 0.0-1.0,
            "solution": "detailed solution if can_resolve is true",
            "reason": "reason for escalation if can_resolve is false",
            "category": "category of the issue",
            "estimated_time": "estimated resolution time"
        }"""
    
    def _create_resolution_prompt(self, title: str, description: str, issue_type: str) -> str:
        return f"""Please analyze and resolve the following ticket:
        
        Title: {title}
        Issue Type: {issue_type}
        Description: {description}
        
        Provide a resolution following the JSON format specified."""
    
    def _parse_ai_response(self, response_text: str) -> Dict[str, Any]:
        """Parse the AI response and return structured data"""
        try:
            # Try to parse JSON response
            response_data = json.loads(response_text)
            
            if response_data.get("can_resolve", False) and response_data.get("confidence", 0) > 0.7:
                return {
                    "success": True,
                    "solution": response_data.get("solution", ""),
                    "confidence": response_data.get("confidence", 0),
                    "category": response_data.get("category", ""),
                    "estimated_time": response_data.get("estimated_time", "")
                }
            else:
                return {
                    "success": False,
                    "reason": response_data.get("reason", "Low confidence in solution"),
                    "confidence": response_data.get("confidence", 0),
                    "suggested_action": response_data.get("solution", "")
                }
        except json.JSONDecodeError:
            # Fallback for non-JSON responses
            return {
                "success": False,
                "reason": "Unable to parse AI response",
                "confidence": 0.0,
                "raw_response": response_text[:500]
            }
    
    async def categorize_ticket(self, title: str, description: str) -> str:
        """Categorize a ticket based on its content"""
        if not self.api_key:
            return "uncategorized"
        
        try:
            client = openai.OpenAI(api_key=self.api_key)
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "Categorize the following ticket into one of these categories: bug, feature, support, maintenance, security, performance. Respond with only the category name."},
                    {"role": "user", "content": f"Title: {title}\nDescription: {description}"}
                ],
                temperature=0.1,
                max_tokens=10
            )
            
            category = response.choices[0].message.content.strip().lower()
            valid_categories = ["bug", "feature", "support", "maintenance", "security", "performance"]
            
            return category if category in valid_categories else "support"
            
        except Exception:
            return "support"
    
    async def suggest_priority(self, title: str, description: str, issue_type: str) -> str:
        """Suggest priority level for a ticket"""
        if not self.api_key:
            return "medium"
        
        try:
            client = openai.OpenAI(api_key=self.api_key)
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "Assess the priority of the following ticket. Consider urgency, impact, and issue type. Respond with only one word: low, medium, high, or critical."},
                    {"role": "user", "content": f"Title: {title}\nType: {issue_type}\nDescription: {description}"}
                ],
                temperature=0.1,
                max_tokens=10
            )
            
            priority = response.choices[0].message.content.strip().lower()
            valid_priorities = ["low", "medium", "high", "critical"]
            
            return priority if priority in valid_priorities else "medium"
            
        except Exception:
            return "medium"