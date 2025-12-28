# User Service

Authentication and user management microservice for StockMarket-No-Brain.

## Features

- Email/password registration and login
- Google OAuth authentication
- JWT token-based authentication
- User profile management
- Persona-based onboarding
- Risk profile capture
- Goal selection

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login with email/password
- `POST /api/auth/google` - Google OAuth login
- `POST /api/auth/refresh` - Refresh access token
- `POST /api/auth/logout` - Logout (invalidate tokens)

### Users
- `GET /api/users/me` - Get current user profile
- `PUT /api/users/me` - Update profile
- `POST /api/users/onboarding` - Complete onboarding
- `GET /api/users/me/preferences` - Get preferences
- `PUT /api/users/me/preferences` - Update preferences

## Development

```bash
# Install dependencies
pip install -r requirements.txt

# Run migrations
alembic upgrade head

# Start development server
uvicorn app.main:app --reload --port 8001

# Run tests
pytest tests/ -v
```

## Environment Variables

See `.env.example` for required environment variables.
