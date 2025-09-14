# AI-Powered Ticketing and Analytics Dashboard

A centralized dashboard application that consolidates organizational tickets with AI-driven resolution capabilities and real-time analytics.

## Features

- **Ticket Management System** - PostgreSQL-backed ticket tracking
- **AI-Driven Resolution** - Automatic ticket resolution with OpenAI integration
- **Human Escalation** - Smart escalation for complex issues
- **Analytics Dashboard** - Real-time insights and metrics
- **Approval Workflows** - Human-resolved ticket approval system

## Tech Stack

- **Backend**: FastAPI (Python)
- **Database**: PostgreSQL
- **Frontend**: React with TypeScript
- **AI**: OpenAI GPT-4
- **Analytics**: Recharts for visualizations
- **Containerization**: Docker & Docker Compose

## Getting Started

### Prerequisites

- Docker and Docker Compose
- Node.js 18+ (for local development)
- Python 3.11+ (for local development)
- OpenAI API Key

### Installation

1. Clone the repository and navigate to the project directory

2. Set up environment variables:
```bash
cp .env.example .env
# Edit .env and add your OpenAI API key
```

3. Start the application with Docker Compose:
```bash
docker-compose up --build
```

4. Access the application:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

### Development Setup

For local development without Docker:

1. Start PostgreSQL:
```bash
docker-compose up db
```

2. Install backend dependencies:
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

3. Install frontend dependencies:
```bash
cd frontend
npm install
npm start
```

## API Endpoints

- `GET /api/tickets` - List all tickets with filtering
- `POST /api/tickets` - Create new ticket
- `GET /api/tickets/{id}` - Get ticket details
- `PUT /api/tickets/{id}` - Update ticket
- `POST /api/tickets/{id}/resolve` - Trigger AI resolution
- `POST /api/tickets/{id}/approve` - Approve human resolution
- `GET /api/analytics/summary` - Get analytics summary
- `GET /api/analytics/trends` - Get ticket trends

## Environment Variables

- `OPENAI_API_KEY` - Your OpenAI API key
- `DATABASE_URL` - PostgreSQL connection string
- `JWT_SECRET` - Secret key for JWT tokens
- `AI_MODEL` - OpenAI model to use (default: gpt-4)

## License

MIT