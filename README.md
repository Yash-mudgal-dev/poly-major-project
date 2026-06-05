# Bolo Messaging Application

A secure, real-time messaging application with end-to-end encryption. Built with FastAPI backend and React frontend.

## Features

- **User Authentication**: Secure registration and login with JWT tokens
- **Real-time Messaging**: Instant message delivery with WebSocket support
- **Message Encryption**: AES-256 encryption for all messages
- **Contact Management**: Add and manage contacts easily
- **Group Chats**: Create and manage group conversations
- **User Profiles**: Customize profile with name, picture, and status
- **Responsive Design**: Works seamlessly on web browsers

## Quick Start

### Using Docker Compose (Recommended)

1. **Clone and setup**
   ```bash
   git clone https://github.com/Yash-mudgal-dev/poly-major-project.git
   cd poly-major-project
   cp backend/.env.example backend/.env
   cp frontend-web/.env.example frontend-web/.env
   ```

2. **Start the application**
   ```bash
   docker-compose up
   ```

3. **Access**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

## Tech Stack

- **Backend**: FastAPI, PostgreSQL, SQLAlchemy
- **Frontend**: React 18, Zustand, Ant Design, Tailwind CSS
- **Encryption**: AES-256 (cryptography library)
- **Authentication**: JWT (python-jose)
- **Infrastructure**: Docker, Docker Compose

## Project Structure

```
├── backend/              # FastAPI backend
│   ├── app/
│   │   ├── models/      # Database models
│   │   ├── schemas/     # Pydantic schemas
│   │   ├── routes/      # API endpoints
│   │   ├── services/    # Business logic
│   │   ├── encryption/  # AES-256 encryption
│   │   └── main.py      # FastAPI app
│   └── requirements.txt
├── frontend-web/         # React frontend
│   ├── src/
│   │   ├── pages/       # Login, Register, Chat pages
│   │   ├── services/    # API & encryption services
│   │   ├── store/       # Zustand state management
│   │   └── styles/      # CSS
│   └── package.json
└── docker-compose.yml   # Docker Compose config
```

## API Endpoints

### Auth
- `POST /api/auth/register` - Register user
- `POST /api/auth/login` - Login user

### Users
- `GET /api/users/me` - Get current user
- `GET /api/users/contacts` - Get contacts
- `POST /api/users/contacts/{id}` - Add contact
- `GET /api/users/search?q={query}` - Search users

### Messages
- `POST /api/messages/send` - Send message
- `GET /api/messages/conversation/{id}` - Get conversation
- `PUT /api/messages/{id}/read` - Mark as read

## Encryption

All messages use AES-256 encryption:
- Client-side encryption before sending
- Server stores encrypted data
- Client-side decryption on receive

## Development

### Backend (Local)
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend (Local)
```bash
cd frontend-web
npm install
npm start
```

## Testing

```bash
# Backend tests
cd backend && pytest tests/

# Frontend tests
cd frontend-web && npm test
```

## Security

- Bcrypt password hashing
- JWT authentication
- AES-256 message encryption
- CORS protection
- Input validation with Pydantic
- Support for HTTPS/WSS

## Deployment

See documentation for deployment on AWS, Google Cloud, Azure, DigitalOcean, etc.

## License

MIT License

## Author

Yash Mudgal - Major Project
