# Security Considerations

## Authentication

- **JWT Tokens**: Used for stateless authentication
- **Password Hashing**: bcrypt with salt rounds
- **Token Expiration**: Configurable (default 30 minutes)
- **Token Storage**: localStorage (consider httpOnly cookies for production)

## Input Validation

- **Backend**: Pydantic v2 schemas validate all inputs
- **Frontend**: Client-side validation + server-side validation
- **SQL Injection**: Prevented by SQLAlchemy ORM (parameterized queries)

## Authorization

- **Group Membership**: Users can only access groups they belong to
- **Admin Roles**: Only admins can modify groups and add members
- **Resource Ownership**: Users can only modify their own resources

## Data Protection

- **Password Storage**: Never stored in plain text, hashed with bcrypt
- **Sensitive Data**: No secrets in code, use environment variables
- **HTTPS**: Required in production (not enforced in dev)

## CORS Configuration

- Configured for specific origins (localhost in dev)
- Credentials allowed for authenticated requests
- Methods and headers restricted appropriately

## Environment Variables

- Never commit `.env` files
- Use `.env.example` as template
- Rotate secrets regularly in production

## Rate Limiting

- Not implemented in current version
- Recommended for production: Add rate limiting middleware

## XSS Prevention

- React escapes content by default
- No `dangerouslySetInnerHTML` used
- Input sanitization on backend

## Recommendations for Production

1. Use HTTPS everywhere
2. Implement rate limiting
3. Use httpOnly cookies for tokens
4. Add CSRF protection
5. Implement audit logging
6. Regular security audits
7. Keep dependencies updated

