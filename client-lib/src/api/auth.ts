/**
 * Authentication API methods.
 */
import { ExpenseSettlementClient } from '../client';
import { Token, User, UserCreate, UserUpdate } from '../types';

export class AuthAPI {
  constructor(private client: ExpenseSettlementClient) {}

  /**
   * Register a new user.
   */
  async register(data: UserCreate): Promise<User> {
    return this.client.request<User>('POST', '/api/auth/register', data);
  }

  /**
   * Login and get access token.
   */
  async login(username: string, password: string): Promise<Token> {
    return this.client.request<Token>('POST', '/api/auth/login', {
      username,
      password,
    });
  }

  /**
   * Get current user profile.
   */
  async getCurrentUser(): Promise<User> {
    return this.client.request<User>('GET', '/api/auth/me');
  }

  /**
   * Update current user profile.
   */
  async updateProfile(data: UserUpdate): Promise<User> {
    return this.client.request<User>('PUT', '/api/auth/me', data);
  }
}

