/**
 * Custom error classes for API client.
 */

export class ApiError extends Error {
  constructor(
    message: string,
    public statusCode: number,
    public detail?: string,
  ) {
    super(message);
    this.name = 'ApiError';
  }
}

export class AuthenticationError extends ApiError {
  constructor(message: string = 'Authentication failed', detail?: string) {
    super(message, 401, detail);
    this.name = 'AuthenticationError';
  }
}

export class NotFoundError extends ApiError {
  constructor(message: string = 'Resource not found', detail?: string) {
    super(message, 404, detail);
    this.name = 'NotFoundError';
  }
}

export class ValidationError extends ApiError {
  constructor(message: string = 'Validation failed', detail?: string) {
    super(message, 422, detail);
    this.name = 'ValidationError';
  }
}

