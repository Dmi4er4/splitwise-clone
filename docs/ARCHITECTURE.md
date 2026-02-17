# Architecture Documentation

## System Architecture

Splitwise Clone follows a three-tier architecture:

1. **Frontend Layer**: React TypeScript application
2. **API Layer**: FastAPI REST backend
3. **Data Layer**: SQLite/PostgreSQL database

## Architecture Diagram

```mermaid
graph TB
    subgraph "Frontend Layer"
        Browser[Browser]
        ReactApp[React App]
        Components[Components]
        Hooks[TanStack Query Hooks]
        ClientLib[Client Library]
    end
    
    subgraph "API Layer"
        FastAPI[FastAPI Server]
        Routers[API Routers]
        Services[Business Logic Services]
        Auth[Authentication]
    end
    
    subgraph "Data Layer"
        SQLAlchemy[SQLAlchemy ORM]
        Database[(SQLite/PostgreSQL)]
    end
    
    Browser --> ReactApp
    ReactApp --> Components
    Components --> Hooks
    Hooks --> ClientLib
    ClientLib --> FastAPI
    FastAPI --> Routers
    Routers --> Auth
    Routers --> Services
    Services --> SQLAlchemy
    SQLAlchemy --> Database
```

## Component Diagram

```
Browser → React App → Client Library → FastAPI → SQLAlchemy → Database
```

## Database Schema

### Entity Relationship Diagram

```mermaid
erDiagram
    User ||--o{ GroupMember : "has"
    Group ||--o{ GroupMember : "has"
    Group ||--o{ Expense : "contains"
    User ||--o{ Expense : "pays"
    Expense ||--o{ ExpenseSplit : "has"
    User ||--o{ ExpenseSplit : "owes"
    
    User {
        int id PK
        string username UK
        string email UK
        string hashed_password
        string full_name
        datetime created_at
        datetime updated_at
    }
    
    Group {
        int id PK
        string name
        string description
        int created_by FK
        datetime created_at
        datetime updated_at
    }
    
    GroupMember {
        int id PK
        int group_id FK
        int user_id FK
        string role
        datetime joined_at
    }
    
    Expense {
        int id PK
        int group_id FK
        int paid_by_user_id FK
        decimal amount
        string currency
        string description
        date expense_date
        datetime created_at
        datetime updated_at
    }
    
    ExpenseSplit {
        int id PK
        int expense_id FK
        int user_id FK
        decimal amount_owed
        bool is_settled
    }
```

### Entities

- **User**: Stores user account information
- **Group**: Represents expense groups
- **GroupMember**: Many-to-many relationship between users and groups
- **Expense**: Individual expenses within a group
- **ExpenseSplit**: Tracks how much each user owes for an expense

### Relationships

- User has many GroupMembers
- Group has many GroupMembers
- Group has many Expenses
- Expense has many ExpenseSplits
- ExpenseSplit belongs to one User and one Expense

## API Design

RESTful API with the following patterns:

- `/api/auth/*` - Authentication endpoints
- `/api/groups/*` - Group management
- `/api/groups/{id}/expenses/*` - Expense management
- `/api/groups/{id}/balance` - Balance calculation

## Frontend Architecture

- **Pages**: Top-level route components
- **Components**: Reusable UI components
- **Hooks**: TanStack Query hooks for data fetching
- **Contexts**: React Context for global state (auth)
- **Client Library**: Type-safe API client

## Data Flow

### Request Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant Component
    participant Hook
    participant ClientLib
    participant FastAPI
    participant Service
    participant Database
    
    User->>Component: User Action
    Component->>Hook: Call Hook Function
    Hook->>ClientLib: API Call
    ClientLib->>FastAPI: HTTP Request
    FastAPI->>FastAPI: Validate Request
    FastAPI->>Service: Business Logic
    Service->>Database: Query Data
    Database-->>Service: Return Data
    Service-->>FastAPI: Processed Result
    FastAPI-->>ClientLib: HTTP Response
    ClientLib-->>Hook: Typed Response
    Hook-->>Component: Update State
    Component-->>User: UI Update
```

### Step-by-Step Flow

1. User action triggers React component
2. Component calls TanStack Query hook
3. Hook uses client library to make API call
4. Backend validates and processes request
5. Response flows back through the same chain
6. UI updates automatically via TanStack Query

## Key Design Patterns

- **Repository Pattern**: Service layer abstracts database access
- **Dependency Injection**: FastAPI dependencies for auth and DB
- **Observer Pattern**: TanStack Query for reactive data fetching
- **Strategy Pattern**: Different split types (equal vs custom)

## API Request Flow

```mermaid
graph LR
    A[Client Request] --> B{Authenticated?}
    B -->|No| C[401 Unauthorized]
    B -->|Yes| D[Validate Input]
    D -->|Invalid| E[400/422 Error]
    D -->|Valid| F[Check Permissions]
    F -->|Forbidden| G[403 Forbidden]
    F -->|Allowed| H[Process Request]
    H --> I[Database Operation]
    I --> J[Return Response]
```

## Balance Calculation Algorithm

The balance calculation uses a netting algorithm to minimize transactions:

```mermaid
graph TD
    A[Get All Expenses] --> B[Calculate Net Balances]
    B --> C[Group by Currency]
    C --> D[For Each Currency]
    D --> E[Find Debtors and Creditors]
    E --> F[Net Mutual Debts]
    F --> G[Generate Minimal Transactions]
    G --> H[Return Balance Summary]
```
