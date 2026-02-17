# API Documentation

## Base URL

```
http://localhost:8000
```

## Authentication

All protected endpoints require a JWT token in the Authorization header:

```
Authorization: Bearer <token>
```

## Authentication Endpoints

### Register User

```http
POST /api/auth/register
Content-Type: application/json

{
  "username": "john_doe",
  "email": "john@example.com",
  "password": "securepassword123",
  "full_name": "John Doe"  // optional
}
```

**Response:**
```json
{
  "id": 1,
  "username": "john_doe",
  "email": "john@example.com",
  "full_name": "John Doe",
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

### Login

```http
POST /api/auth/login
Content-Type: application/json

{
  "username": "john_doe",
  "password": "securepassword123"
}
```

**Response:**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer"
}
```

### Get Current User

```http
GET /api/auth/me
Authorization: Bearer <token>
```

### Update User Profile

```http
PUT /api/auth/me
Authorization: Bearer <token>
Content-Type: application/json

{
  "email": "newemail@example.com",  // optional
  "full_name": "New Name"  // optional
}
```

## Group Endpoints

### List Groups

```http
GET /api/groups/
Authorization: Bearer <token>
```

**Response:**
```json
[
  {
    "id": 1,
    "name": "Trip to Paris",
    "description": "Summer vacation",
    "created_by": 1,
    "created_at": "2024-01-01T00:00:00Z",
    "updated_at": "2024-01-01T00:00:00Z",
    "members": [...]
  }
]
```

### Create Group

```http
POST /api/groups/
Authorization: Bearer <token>
Content-Type: application/json

{
  "name": "Trip to Paris",
  "description": "Summer vacation"  // optional
}
```

### Get Group Details

```http
GET /api/groups/{group_id}
Authorization: Bearer <token>
```

### Update Group

```http
PUT /api/groups/{group_id}
Authorization: Bearer <token>
Content-Type: application/json

{
  "name": "Updated Name",
  "description": "Updated description"
}
```

### Delete Group

```http
DELETE /api/groups/{group_id}
Authorization: Bearer <token>
```

### Add Member

```http
POST /api/groups/{group_id}/members
Authorization: Bearer <token>
Content-Type: application/json

{
  "user_id": 2  // or "username": "jane_doe" or "email": "jane@example.com"
}
```

### Remove Member

```http
DELETE /api/groups/{group_id}/members/{user_id}
Authorization: Bearer <token>
```

## Expense Endpoints

### Create Expense

```http
POST /api/groups/{group_id}/expenses
Authorization: Bearer <token>
Content-Type: application/json

{
  "amount": "100.00",
  "description": "Dinner at restaurant",
  "expense_date": "2024-01-15",
  "split_type": "equal"  // or "custom"
}
```

For custom splits:
```json
{
  "amount": "100.00",
  "description": "Dinner at restaurant",
  "expense_date": "2024-01-15",
  "split_type": "custom",
  "splits": [
    {"user_id": 1, "amount_owed": "50.00"},
    {"user_id": 2, "amount_owed": "50.00"}
  ]
}
```

### Get Expense History

```http
GET /api/groups/{group_id}/expenses?page=1&limit=20
Authorization: Bearer <token>
```

**Query Parameters:**
- `page` (optional): Page number (default: 1)
- `limit` (optional): Items per page (default: 20, max: 100)

### Get Expense Details

```http
GET /api/groups/{group_id}/expenses/{expense_id}
Authorization: Bearer <token>
```

### Get Balance Summary

```http
GET /api/groups/{group_id}/balance
Authorization: Bearer <token>
```

**Response:**
```json
{
  "group_id": 1,
  "balances": [
    {
      "user_id": 1,
      "username": "john_doe",
      "balances": {
        "2": "25.50"
      }
    }
  ]
}
```

## Error Responses

All errors follow this format:

```json
{
  "detail": "Error message"
}
```

### Status Codes

- `200` - Success
- `201` - Created
- `204` - No Content
- `400` - Bad Request
- `401` - Unauthorized
- `403` - Forbidden
- `404` - Not Found
- `422` - Validation Error
- `500` - Internal Server Error

## Interactive API Documentation

FastAPI automatically generates interactive API documentation:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

