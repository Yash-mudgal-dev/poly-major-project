# Architecture Documentation

## System Overview

Bolo is a secure messaging application with a clear separation between backend and frontend services.

```
┌─────────────────┐         ┌─────────────────┐
│   Web Browser   │         │  React Frontend │
│                 │◄───────►│  (port 3000)    │
└─────────────────┘  HTTPS  └─────────────────┘
                              │
                              │ REST API + WebSocket
                              │
                     ┌────────▼────────┐
                     │   FastAPI       │
                     │   Backend       │
                     │   (port 8000)   │
                     └────────┬────────┘
                              │
                              │ SQL
                              │
                     ┌────────▼────────┐
                     │   PostgreSQL    │
                     │   Database      │
                     └─────────────────┘
```

## Component Architecture

### Backend Architecture

```
FastAPI Application
│
├── Routes Layer
│   ├── Authentication Routes (/auth)
│   ├── User Routes (/users)
│   ├── Message Routes (/messages)
│   └── Group Routes (/groups)
│
├── Service Layer
│   ├── UserService
│   ├── MessageService
│   └── GroupService
│
├── Encryption Layer
│   └── EncryptionService
│
├── Database Layer
│   ├── Models (ORM)
│   ├── Schemas (Validation)
│   └── SessionLocal (Connections)
│
└── Authentication Layer
    └── JWT Token Management
```

### Frontend Architecture

```
React Application
│
├── Pages
│   ├── LoginPage
│   ├── RegisterPage
│   └── ChatPage
│
├── Components
│   ├── MessageList
│   ├── ContactList
│   ├── InputBox
│   └── Header
│
├── Services
│   ├── API Service (axios)
│   └── Encryption Service (CryptoJS)
│
├── Store (Zustand)
│   ├── AuthStore
│   └── ChatStore
│
└── Styles
    ├── index.css
    └── ChatPage.css
```

## Data Flow

### Authentication Flow

```
1. User Registration/Login
   ├─► Frontend: Collect credentials
   ├─► API: POST /auth/register or /auth/login
   ├─► Backend: Validate & hash password
   ├─► Database: Store/retrieve user
   ├─► Backend: Generate JWT token
   └─► Frontend: Store token & redirect to chat

2. Subsequent Requests
   ├─► Frontend: Add token to Authorization header
   ├─► Backend: Verify JWT token
   ├─► Backend: Extract user_id from token
   └─► Route handler: Process request
```

### Messaging Flow

```
1. Send Message
   ├─► Frontend: User types message
   ├─► Frontend: Encrypt with AES-256
   ├─► Frontend: Send to API (POST /messages/send)
   ├─► Backend: Receive encrypted content
   ├─► Backend: Store in database
   └─► Backend: Return encrypted message to sender

2. Receive Message (Future WebSocket)
   ├─► Database: New message for user
   ├─► Backend: Push via WebSocket
   ├─► Frontend: Receive encrypted message
   ├─► Frontend: Decrypt with AES-256
   └─► Frontend: Display decrypted message

3. Message History
   ├─► Frontend: Request conversation history
   ├─► Backend: Query messages from DB
   ├─► Backend: Return encrypted messages
   ├─► Frontend: Decrypt each message
   └─► Frontend: Display conversation
```

### Encryption Flow

```
Sending:
┌───────────────────────────────────────────────────┐
│ Message: "Hello"                                  │
├───────────────────────────────────────────────────┤
│ Client encrypts:                                  │
│ - Generate random salt (16 bytes)                 │
│ - Derive key from master key + salt (PBKDF2)     │
│ - Encrypt with Fernet (AES-128-CBC)              │
│ - Base64 encode(salt + ciphertext)                │
├───────────────────────────────────────────────────┤
│ Encrypted: "gAAAAABl7Lp2fQx..."                  │
└───────────────────────────────────────────────────┘
                    ↓
            (Send to server)
                    ↓
┌───────────────────────────────────────────────────┐
│ Database stores encrypted:                        │
│ "gAAAAABl7Lp2fQx..."                             │
└───────────────────────────────────────────────────┘

Receiving:
┌───────────────────────────────────────────────────┐
│ Database retrieves encrypted:                     │
│ "gAAAAABl7Lp2fQx..."                             │
├───────────────────────────────────────────────────┤
│ Client decrypts:                                  │
│ - Base64 decode                                   │
│ - Extract salt (first 16 bytes)                   │
│ - Derive key from master key + salt              │
│ - Decrypt ciphertext with Fernet                  │
├───────────────────────────────────────────────────┤
│ Message: "Hello"                                  │
└───────────────────────────────────────────────────┘
```

## Database Schema

### Users Table
```sql
CREATE TABLE users (
  id INTEGER PRIMARY KEY,
  username VARCHAR(50) UNIQUE NOT NULL,
  email VARCHAR(100) UNIQUE NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  full_name VARCHAR(100),
  profile_picture VARCHAR(500),
  status VARCHAR(255) DEFAULT 'Hey there!',
  is_active BOOLEAN DEFAULT TRUE,
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW()
);
```

### Messages Table
```sql
CREATE TABLE messages (
  id INTEGER PRIMARY KEY,
  sender_id INTEGER FOREIGN KEY,
  receiver_id INTEGER FOREIGN KEY,
  group_id INTEGER FOREIGN KEY,
  content TEXT NOT NULL,
  is_encrypted BOOLEAN DEFAULT TRUE,
  is_read BOOLEAN DEFAULT FALSE,
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW()
);
```

### Groups Table
```sql
CREATE TABLE groups (
  id INTEGER PRIMARY KEY,
  name VARCHAR(100) NOT NULL,
  description TEXT,
  created_by INTEGER FOREIGN KEY,
  group_picture VARCHAR(500),
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW()
);
```

### Contacts Table (Many-to-Many)
```sql
CREATE TABLE contacts (
  user_id INTEGER FOREIGN KEY,
  contact_id INTEGER FOREIGN KEY,
  PRIMARY KEY (user_id, contact_id)
);
```

### Group Members Table (Many-to-Many)
```sql
CREATE TABLE group_members (
  group_id INTEGER FOREIGN KEY,
  user_id INTEGER FOREIGN KEY,
  PRIMARY KEY (group_id, user_id)
);
```

## Security Architecture

### Backend Security
1. **Password Security**
   - Bcrypt hashing with salt
   - Min 6 characters required
   - Never stored in plaintext

2. **Token Security**
   - JWT tokens with expiration
   - Secret key in environment
   - Token validation on every request
   - HTTPBearer token extraction

3. **Database Security**
   - Parameterized queries (SQLAlchemy)
   - No SQL injection possible
   - Connection pooling
   - Environment-based configuration

4. **Message Encryption**
   - AES-256 encryption (Fernet)
   - Client-side encryption before transmission
   - Server never stores plaintext
   - Decryption only on authorized client

### Frontend Security
1. **Token Management**
   - Stored in localStorage
   - Sent with every API request
   - Cleared on logout
   - Redirects to login on 401

2. **Input Validation**
   - Email validation
   - Username validation
   - Message validation
   - Pydantic schema validation on backend

3. **CORS Protection**
   - Configurable allowed origins
   - Credentials allowed
   - Preflight requests handled

## Scalability Considerations

### Horizontal Scaling
- **Stateless API**: No session affinity required
- **Load Balancer**: Distribute traffic across instances
- **Database**: Single PostgreSQL (future: replication)
- **Message Queue**: Redis for real-time (future)

### Performance Optimization
- **Database Indexing**: Indexes on frequently queried fields
- **Connection Pooling**: Reuse database connections
- **Caching**: Redis for session/token caching
- **Pagination**: Limit results per request
- **Lazy Loading**: Load messages on demand

### Future Enhancements
- WebSocket for real-time updates
- Message queue for async tasks
- Redis for caching and sessions
- CDN for static assets
- Read replicas for database
- Sharding for massive scale

## Deployment Architecture

```
Internet
  │
  ├─► CDN (Static files)
  │
  ├─► Load Balancer
  │    │
  │    ├─► FastAPI Instance 1
  │    ├─► FastAPI Instance 2
  │    └─► FastAPI Instance N
  │
  └─► Database
       ├─► Primary (Write)
       ├─► Replica 1 (Read)
       └─► Replica 2 (Read)
```

## API Response Format

### Success Response
```json
{
  "id": 1,
  "username": "john_doe",
  "email": "john@example.com",
  "created_at": "2024-01-01T00:00:00"
}
```

### Error Response
```json
{
  "detail": "Invalid email or password"
}
```

### List Response
```json
[
  { "id": 1, "name": "Item 1" },
  { "id": 2, "name": "Item 2" }
]
```

## Technology Decisions

### Why FastAPI?
- Async support for real-time features
- Automatic API documentation (Swagger)
- Type hints with Pydantic validation
- High performance
- Easy to test

### Why React?
- Component-based architecture
- Large ecosystem
- Easy state management with Zustand
- Responsive design with Ant Design

### Why PostgreSQL?
- ACID compliance
- JSON support for future features
- Full-text search capabilities
- Many-to-many relationship support

### Why Zustand?
- Lightweight state management
- Simple API
- No boilerplate
- Good for small to medium apps

### Why Docker?
- Consistent development environment
- Easy deployment
- Service isolation
- Development and production parity

## Monitoring and Logging

### Backend Logging
- FastAPI request logging
- Database query logging
- Error tracking
- Performance metrics

### Frontend Error Tracking
- Console error logging
- API error handling
- User action logging

### Future Improvements
- ELK stack for log aggregation
- Prometheus for metrics
- Sentry for error tracking
- DataDog for monitoring
