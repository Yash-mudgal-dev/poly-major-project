# API Specification

## Base URL
```
http://localhost:8000/api
```

## Authentication
All endpoints (except `/auth/register` and `/auth/login`) require ****** authentication.

### Header
```
Authorization: ******
```

---

## Auth Endpoints

### Register User
- **Endpoint**: `POST /auth/register`
- **Description**: Register a new user account
- **Request Body**:
  ```json
  {
    "username": "string (3-50 chars)",
    "email": "email@example.com",
    "password": "string (min 6 chars)",
    "full_name": "string (optional)"
  }
  ```
- **Response** (200):
  ```json
  {
    "access_token": "string",
    "token_type": "bearer",
    "user": {
      "id": 1,
      "username": "string",
      "email": "string",
      "full_name": "string",
      "profile_picture": "string",
      "status": "string",
      "is_active": true,
      "created_at": "2024-01-01T00:00:00"
    }
  }
  ```
- **Errors**:
  - 400: Email or username already registered
  - 400: Invalid email format
  - 400: Password too short

### Login User
- **Endpoint**: `POST /auth/login`
- **Description**: Authenticate user and get access token
- **Request Body**:
  ```json
  {
    "email": "email@example.com",
    "password": "string"
  }
  ```
- **Response** (200): Same as register response
- **Errors**:
  - 401: Invalid email or password

---

## User Endpoints

### Get Current User Profile
- **Endpoint**: `GET /users/me`
- **Description**: Get authenticated user's profile
- **Authentication**: Required
- **Response** (200):
  ```json
  {
    "id": 1,
    "username": "string",
    "email": "string",
    "full_name": "string",
    "profile_picture": "string",
    "status": "string",
    "is_active": true,
    "created_at": "2024-01-01T00:00:00"
  }
  ```

### Update User Profile
- **Endpoint**: `PUT /users/me`
- **Description**: Update authenticated user's profile
- **Authentication**: Required
- **Request Body**:
  ```json
  {
    "full_name": "string (optional)",
    "profile_picture": "string (optional)",
    "status": "string (optional)"
  }
  ```
- **Response** (200): Updated user object

### Get User by ID
- **Endpoint**: `GET /users/{user_id}`
- **Description**: Get specific user's public profile
- **Authentication**: Required
- **Parameters**: `user_id` (integer)
- **Response** (200): User object
- **Errors**:
  - 404: User not found

### Search Users
- **Endpoint**: `GET /users/search?q={query}`
- **Description**: Search users by username, email, or name
- **Authentication**: Required
- **Parameters**: 
  - `q` (query string, min 1 char)
  - `limit` (optional, default 20, max 100)
- **Response** (200):
  ```json
  [
    {
      "id": 1,
      "username": "string",
      "email": "string",
      "full_name": "string",
      "profile_picture": "string",
      "status": "string"
    }
  ]
  ```

### Get Contacts
- **Endpoint**: `GET /users/contacts`
- **Description**: Get authenticated user's contacts list
- **Authentication**: Required
- **Response** (200): Array of user objects

### Add Contact
- **Endpoint**: `POST /users/contacts/{contact_id}`
- **Description**: Add user as contact
- **Authentication**: Required
- **Parameters**: `contact_id` (integer)
- **Response** (200):
  ```json
  {
    "message": "Contact added successfully"
  }
  ```
- **Errors**:
  - 404: User or contact not found

---

## Message Endpoints

### Send Message
- **Endpoint**: `POST /messages/send`
- **Description**: Send message to user or group
- **Authentication**: Required
- **Request Body**:
  ```json
  {
    "content": "string",
    "receiver_id": "integer (null for group)",
    "group_id": "integer (null for direct)",
    "is_encrypted": true
  }
  ```
- **Response** (200):
  ```json
  {
    "id": 1,
    "sender_id": 1,
    "receiver_id": 2,
    "group_id": null,
    "content": "string (decrypted for response)",
    "is_encrypted": true,
    "is_read": false,
    "created_at": "2024-01-01T00:00:00",
    "sender": {
      "id": 1,
      "username": "string",
      "email": "string",
      "full_name": "string"
    }
  }
  ```
- **Errors**:
  - 404: Recipient not found
  - 400: Invalid message content

### Get Conversation
- **Endpoint**: `GET /messages/conversation/{other_user_id}`
- **Description**: Get message conversation with another user
- **Authentication**: Required
- **Parameters**:
  - `other_user_id` (integer)
  - `limit` (optional, default 50, max 100)
  - `offset` (optional, default 0)
- **Response** (200): Array of message objects
- **Errors**:
  - 404: User not found

### Get Message
- **Endpoint**: `GET /messages/{message_id}`
- **Description**: Get specific message
- **Authentication**: Required
- **Parameters**: `message_id` (integer)
- **Response** (200): Message object (decrypted)
- **Errors**:
  - 404: Message not found
  - 403: Not authorized to view message

### Mark Message as Read
- **Endpoint**: `PUT /messages/{message_id}/read`
- **Description**: Mark message as read
- **Authentication**: Required
- **Parameters**: `message_id` (integer)
- **Request Body**:
  ```json
  {
    "is_read": true
  }
  ```
- **Response** (200):
  ```json
  {
    "message": "Message marked as read"
  }
  ```
- **Errors**:
  - 404: Message not found
  - 403: Not authorized

---

## Group Endpoints

### Create Group
- **Endpoint**: `POST /groups`
- **Description**: Create new group chat
- **Authentication**: Required
- **Request Body**:
  ```json
  {
    "name": "string",
    "description": "string (optional)"
  }
  ```
- **Response** (200): Group object

### Get User Groups
- **Endpoint**: `GET /groups`
- **Description**: Get all groups user is member of
- **Authentication**: Required
- **Response** (200): Array of group objects

### Get Group Details
- **Endpoint**: `GET /groups/{group_id}`
- **Description**: Get group details and messages
- **Authentication**: Required
- **Parameters**: `group_id` (integer)
- **Response** (200):
  ```json
  {
    "id": 1,
    "name": "string",
    "description": "string",
    "created_by": 1,
    "group_picture": "string",
    "created_at": "2024-01-01T00:00:00",
    "members": [
      {
        "id": 1,
        "username": "string",
        "email": "string",
        "full_name": "string",
        "profile_picture": "string",
        "status": "string"
      }
    ],
    "messages": [
      {
        "id": 1,
        "sender_id": 1,
        "content": "string",
        "created_at": "2024-01-01T00:00:00",
        "sender": {}
      }
    ]
  }
  ```

### Add Group Member
- **Endpoint**: `POST /groups/{group_id}/members/{user_id}`
- **Description**: Add member to group
- **Authentication**: Required
- **Parameters**:
  - `group_id` (integer)
  - `user_id` (integer)
- **Response** (200):
  ```json
  {
    "message": "Member added successfully"
  }
  ```

---

## Error Responses

All error responses follow this format:

```json
{
  "detail": "Error message describing what went wrong"
}
```

### Common HTTP Status Codes

- **200**: Successful request
- **400**: Bad request (validation error)
- **401**: Unauthorized (invalid/missing token)
- **403**: Forbidden (not authorized to perform action)
- **404**: Resource not found
- **409**: Conflict (resource already exists)
- **422**: Unprocessable entity (validation error)
- **500**: Internal server error

---

## Rate Limiting

Currently not implemented but recommended for production:
- Login: 5 requests per minute
- Register: 3 requests per minute
- Message send: 60 requests per minute
- General API: 1000 requests per minute

---

## Pagination

For endpoints that return lists:

**Query Parameters**:
- `limit`: Number of items per page (default: 50, max: 100)
- `offset`: Number of items to skip (default: 0)

**Response Header**:
```
X-Total-Count: {total_items}
X-Page-Count: {total_pages}
```

---

## Encryption Details

### Message Content
- **Algorithm**: Fernet (symmetric encryption)
- **Key Derivation**: PBKDF2 with SHA256
- **Iterations**: 100,000
- **Salt**: 16 bytes random
- **Encoding**: Base64 UTF-8

### Request/Response
- Encrypted messages are sent as base64-encoded strings
- Client decrypts before display
- Never store plaintext on server

---

## WebSocket Events (Future)

```
Connect: ws://localhost:8000/ws/{user_id}?token={token}

Events:
- message.new: New message received
- user.status: User status changed (online/offline)
- user.typing: User is typing
- message.read: Message was read
```

---

## Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI Schema**: http://localhost:8000/openapi.json
