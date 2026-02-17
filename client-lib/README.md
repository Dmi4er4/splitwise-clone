# Splitwise Clone Client Library

TypeScript client library for the Splitwise Clone API.

## Installation

```bash
npm install @splitwise-clone/client
```

## Usage

```typescript
import { ExpenseSettlementClient } from '@splitwise-clone/client';

const client = new ExpenseSettlementClient('http://localhost:8000');

// Set authentication token
client.setToken('your-jwt-token');

// Use API methods
const auth = client.auth;
const groups = client.groups;
const expenses = client.expenses;
```

## API Methods

### Authentication

- `auth.register(data)` - Register a new user
- `auth.login(username, password)` - Login and get token
- `auth.getCurrentUser()` - Get current user profile
- `auth.updateProfile(data)` - Update user profile

### Groups

- `groups.getGroups()` - Get all groups
- `groups.createGroup(data)` - Create a group
- `groups.getGroup(id)` - Get group details
- `groups.updateGroup(id, data)` - Update a group
- `groups.deleteGroup(id)` - Delete a group
- `groups.addMember(groupId, data)` - Add member to group
- `groups.removeMember(groupId, userId)` - Remove member from group

### Expenses

- `expenses.createExpense(groupId, data)` - Create an expense
- `expenses.getExpenses(groupId, page?, limit?)` - Get expense history
- `expenses.getExpense(groupId, expenseId)` - Get expense details
- `expenses.getBalance(groupId)` - Get balance summary

## Error Handling

The client throws custom error classes:

- `AuthenticationError` - 401 errors
- `NotFoundError` - 404 errors
- `ValidationError` - 422 errors
- `ApiError` - Other API errors

