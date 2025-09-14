# AI-Powered Ticketing and Analytics Dashboard

A comprehensive ticketing system with AI-driven resolution capabilities, real-time analytics, and modern web interface.

## 🌟 Features

### Core Features
- **Ticket Management System**: Complete CRUD operations for support tickets
- **AI-Driven Resolution**: Automatic ticket resolution using OpenAI GPT models
- **User Management**: Role-based access control (Admin, Agent, User)
- **Real-time Analytics**: Comprehensive dashboard with performance metrics
- **Modern UI**: React-based frontend with responsive design

### AI Capabilities
- **Automatic Resolution**: AI attempts to resolve tickets based on description and type
- **Confidence Scoring**: AI provides confidence scores for resolution quality
- **Escalation Logic**: Low-confidence resolutions are escalated to human agents
- **Learning Loop**: Track AI success rates and improvement over time

### Analytics & Insights
- **Performance Metrics**: Resolution times, success rates, ticket volumes
- **Visual Dashboard**: Charts and graphs for data visualization
- **Trend Analysis**: Track performance over time
- **AI Effectiveness**: Monitor AI vs human resolution statistics

## 🏗️ Architecture

### Backend (Python/FastAPI)
- **FastAPI**: Modern, fast web framework for building APIs
- **PostgreSQL**: Robust database for ticket and user data
- **SQLAlchemy**: ORM for database operations with async support
- **OpenAI Integration**: GPT-4o-mini for intelligent ticket resolution
- **JWT Authentication**: Secure token-based authentication

### Frontend (React/TypeScript)
- **React 18**: Modern React with hooks and functional components
- **TypeScript**: Type-safe development
- **Tailwind CSS**: Utility-first CSS framework
- **React Query**: Data fetching and state management
- **React Router**: Client-side routing

### Database Schema
- **Users**: Authentication and role management
- **Tickets**: Core ticket data with status tracking
- **Comments**: Ticket communication history
- **AI Attempts**: Track AI resolution attempts and success
- **Analytics**: Performance metrics and insights

## 🚀 Quick Start

### Prerequisites
- Docker and Docker Compose
- OpenAI API Key (for AI features)
- Node.js 18+ (for development)
- Python 3.11+ (for development)

### Development Setup

1. **Clone and Setup**
   ```bash
   git clone <repository>
   cd ticketing-system
   cp .env.example .env
   ```

2. **Configure Environment**
   Edit `.env` file with your settings:
   ```env
   OPENAI_API_KEY=your-openai-api-key-here
   DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/ticketing_system
   SECRET_KEY=your-super-secret-key-change-in-production
   ```

3. **Start Development Environment**
   ```bash
   ./start-dev.sh
   ```

4. **Access Application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8001
   - API Docs: http://localhost:8001/docs

### Production Deployment

1. **Configure Environment**
   ```bash
   cp .env.example .env
   # Edit .env with production values
   ```

2. **Deploy with Docker**
   ```bash
   ./start-prod.sh
   ```

3. **Access Application**
   - Application: http://localhost
   - API Documentation: http://localhost:8001/docs

## 👤 Default Users

The system comes with pre-configured users for testing:

| Username | Password | Role  | Description |
|----------|----------|-------|-------------|
| admin    | admin123 | Admin | Full system access |
| agent1   | agent123 | Agent | Ticket management and AI control |
| user1    | user123  | User  | Basic ticket creation and viewing |

**⚠️ Important**: Change these passwords in production!

## 📊 Dashboard Overview

### Main Dashboard
- **Ticket Statistics**: Total, open, resolved, and pending tickets
- **AI Performance**: Success rate and resolution breakdown
- **Visual Analytics**: Charts showing ticket distribution by status, priority, and type
- **Resolution Metrics**: AI vs human resolution comparison

### Ticket Management
- **Create Tickets**: Simple form for ticket creation
- **List View**: Filterable and searchable ticket list
- **Detail View**: Complete ticket information with comments
- **Status Tracking**: Real-time status updates

### Analytics Page
- **Performance Metrics**: Detailed statistics and trends
- **AI Effectiveness**: Track AI resolution success rates
- **Volume Analysis**: Ticket volume trends over time
- **Resolution Times**: Average resolution time analytics

## 🤖 AI Resolution System

### How It Works
1. **Ticket Creation**: New tickets are automatically sent to AI for analysis
2. **AI Processing**: GPT-4o-mini analyzes the ticket and provides resolution
3. **Confidence Assessment**: AI assigns confidence score (0.0 - 1.0)
4. **Auto-Resolution**: High confidence (≥0.7) tickets are automatically resolved
5. **Escalation**: Low confidence tickets are escalated to human agents

### AI Prompt Engineering
The system uses carefully crafted prompts to:
- Analyze ticket content and categorize issues
- Provide step-by-step resolution instructions
- Assess confidence in the provided solution
- Handle various ticket types (technical, billing, account, etc.)

### Resolution Types
- **Technical Issues**: Troubleshooting steps and solutions
- **Account Questions**: Account management guidance
- **Billing Inquiries**: Billing information and processes
- **Feature Requests**: Acknowledgment and routing
- **General Support**: FAQ-style responses

## 🔧 API Documentation

### Authentication Endpoints
- `POST /api/v1/auth/login` - User login
- `GET /api/v1/auth/me` - Get current user info

### Ticket Endpoints
- `GET /api/v1/tickets` - List tickets (with filtering)
- `POST /api/v1/tickets` - Create new ticket
- `GET /api/v1/tickets/{id}` - Get ticket details
- `PUT /api/v1/tickets/{id}` - Update ticket
- `POST /api/v1/tickets/{id}/ai-resolve` - Trigger AI resolution

### Analytics Endpoints
- `GET /api/v1/analytics/overview` - Get analytics dashboard data

### Comment Endpoints
- `GET /api/v1/tickets/{id}/comments` - Get ticket comments
- `POST /api/v1/comments` - Add comment to ticket

## 🔒 Security Features

### Authentication & Authorization
- **JWT Tokens**: Secure token-based authentication
- **Role-Based Access**: Different permissions for Admin, Agent, and User roles
- **Password Hashing**: Bcrypt for secure password storage

### API Security
- **Rate Limiting**: Prevent API abuse
- **CORS Configuration**: Secure cross-origin requests
- **Input Validation**: Pydantic models for request validation
- **SQL Injection Prevention**: SQLAlchemy ORM protection

### Infrastructure Security
- **Docker Security**: Non-root users in containers
- **Nginx Security**: Security headers and proxy configuration
- **Environment Variables**: Secure configuration management

## 🎨 UI/UX Features

### Modern Design
- **Responsive Layout**: Works on desktop, tablet, and mobile
- **Dark/Light Theme**: Comfortable viewing in any environment
- **Intuitive Navigation**: Easy-to-use sidebar and breadcrumb navigation
- **Loading States**: Smooth loading indicators and skeleton screens

### User Experience
- **Real-time Updates**: Live data updates without page refresh
- **Toast Notifications**: User feedback for actions
- **Form Validation**: Client-side and server-side validation
- **Keyboard Shortcuts**: Power user features

### Accessibility
- **ARIA Labels**: Screen reader compatibility
- **Keyboard Navigation**: Full keyboard accessibility
- **Color Contrast**: WCAG compliant color schemes
- **Focus Management**: Logical focus flow

## 📈 Performance & Scalability

### Backend Performance
- **Async Operations**: Non-blocking database operations
- **Connection Pooling**: Efficient database connections
- **Caching Strategy**: Redis integration ready
- **API Pagination**: Efficient data loading

### Frontend Performance
- **Code Splitting**: Lazy loading of components
- **Bundle Optimization**: Tree shaking and minification
- **Image Optimization**: Responsive images and lazy loading
- **State Management**: Efficient React Query caching

### Database Optimization
- **Indexing Strategy**: Optimized database indexes
- **Query Optimization**: Efficient SQL queries
- **Connection Management**: Async connection pooling
- **Migration System**: Alembic for database versioning

## 🛠️ Development

### Project Structure
```
ticketing-system/
├── ticketing/           # Backend Python package
│   ├── models.py       # Database models
│   ├── routes.py       # API routes
│   ├── auth.py         # Authentication logic
│   ├── ai_service.py   # AI integration
│   └── database.py     # Database configuration
├── frontend/           # React frontend
│   ├── src/
│   │   ├── components/ # Reusable components
│   │   ├── pages/      # Page components
│   │   ├── stores/     # State management
│   │   └── lib/        # Utilities
│   └── public/         # Static assets
├── docker-compose.yml  # Docker orchestration
└── README.md          # This file
```

### Development Commands

#### Backend Development
```bash
# Install dependencies
pip install -r requirements.txt

# Run database migrations
python init_db.py

# Start development server
cd ticketing && python -m uvicorn main:app --reload

# Run tests
pytest
```

#### Frontend Development
```bash
# Install dependencies
cd frontend && npm install

# Start development server
npm run dev

# Build for production
npm run build

# Run linting
npm run lint
```

### Adding New Features

#### Adding a New API Endpoint
1. Define Pydantic schemas in `schemas.py`
2. Add route handler in `routes.py`
3. Update database models if needed
4. Add tests for the new endpoint

#### Adding a New Frontend Page
1. Create page component in `src/pages/`
2. Add route in `App.tsx`
3. Update navigation in `Layout.tsx`
4. Add any new API calls to `lib/api.ts`

## 🧪 Testing

### Backend Testing
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=ticketing

# Run specific test file
pytest tests/test_tickets.py
```

### Frontend Testing
```bash
# Run tests
npm test

# Run tests with coverage
npm run test:coverage

# Run E2E tests
npm run test:e2e
```

## 🚀 Deployment Options

### Docker Deployment (Recommended)
- **Single Command**: `./start-prod.sh`
- **Orchestration**: Docker Compose for all services
- **Scalability**: Easy to scale individual services
- **Isolation**: Containerized environment

### Cloud Deployment
- **AWS**: ECS/EKS with RDS PostgreSQL
- **Google Cloud**: Cloud Run with Cloud SQL
- **Azure**: Container Instances with Azure Database
- **Heroku**: Easy deployment with Heroku Postgres

### Traditional Deployment
- **Linux Server**: Nginx + Gunicorn + PostgreSQL
- **Process Management**: Systemd or Supervisor
- **SSL**: Let's Encrypt certificates
- **Monitoring**: Prometheus + Grafana

## 🔍 Monitoring & Observability

### Application Monitoring
- **Health Checks**: Built-in health endpoints
- **Logging**: Structured logging with levels
- **Metrics**: Performance and usage metrics
- **Error Tracking**: Exception monitoring

### Infrastructure Monitoring
- **Container Health**: Docker health checks
- **Database Monitoring**: PostgreSQL metrics
- **Resource Usage**: CPU, memory, disk monitoring
- **Network Monitoring**: Request/response metrics

## 🤝 Contributing

### Development Workflow
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new features
5. Ensure all tests pass
6. Submit a pull request

### Code Standards
- **Python**: Follow PEP 8, use type hints
- **TypeScript**: Strict mode, proper typing
- **Git**: Conventional commit messages
- **Documentation**: Update docs for new features

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

### Documentation
- **API Docs**: Available at `/docs` endpoint
- **Code Comments**: Inline documentation
- **README Files**: Detailed setup instructions

### Community
- **Issues**: GitHub Issues for bug reports
- **Discussions**: GitHub Discussions for questions
- **Wiki**: Additional documentation and guides

### Commercial Support
For enterprise deployments and custom features, contact the development team.

---

## 🔄 Changelog

### Version 1.0.0 (Current)
- ✅ Initial release
- ✅ Core ticket management system
- ✅ AI-powered resolution
- ✅ User authentication and authorization
- ✅ Analytics dashboard
- ✅ Docker deployment
- ✅ Comprehensive documentation

### Roadmap
- 🔄 Email notifications
- 🔄 Advanced analytics with charts
- 🔄 Mobile app
- 🔄 Integration with external systems
- 🔄 Advanced AI training features
- 🔄 Multi-language support

---

**Built with ❤️ for efficient customer support and AI-powered automation**