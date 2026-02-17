/**
 * Main API client class.
 */
import axios, { AxiosInstance, AxiosError } from 'axios';

import { AuthAPI } from './api/auth';
import { ExpensesAPI } from './api/expenses';
import { GroupsAPI } from './api/groups';
import { ApiError, AuthenticationError, NotFoundError, ValidationError } from './errors';

export class ExpenseSettlementClient {
  private axiosInstance: AxiosInstance;
  private token: string | null = null;

  public readonly auth: AuthAPI;
  public readonly groups: GroupsAPI;
  public readonly expenses: ExpensesAPI;

  constructor(baseUrl: string, token?: string) {
    this.axiosInstance = axios.create({
      baseURL: baseUrl,
      headers: {
        'Content-Type': 'application/json',
      },
    });

    if (token) {
      this.setToken(token);
    }

    // Initialize API classes
    this.auth = new AuthAPI(this);
    this.groups = new GroupsAPI(this);
    this.expenses = new ExpensesAPI(this);

    // Add response interceptor for error handling
    this.axiosInstance.interceptors.response.use(
      (response) => response,
      (error: AxiosError) => {
        return Promise.reject(this.handleError(error));
      },
    );
  }

  /**
   * Set authentication token.
   */
  setToken(token: string): void {
    this.token = token;
    this.axiosInstance.defaults.headers.common['Authorization'] = `Bearer ${token}`;
  }

  /**
   * Clear authentication token.
   */
  clearToken(): void {
    this.token = null;
    delete this.axiosInstance.defaults.headers.common['Authorization'];
  }

  /**
   * Get current token.
   */
  getToken(): string | null {
    return this.token;
  }

  /**
   * Handle API errors.
   */
  private handleError(error: AxiosError): ApiError {
    if (error.response) {
      const status = error.response.status;
      const data = error.response.data as { detail?: string };

      switch (status) {
        case 401:
          return new AuthenticationError('Authentication failed', data.detail);
        case 404:
          return new NotFoundError('Resource not found', data.detail);
        case 422:
          return new ValidationError('Validation failed', data.detail);
        default:
          return new ApiError(
            data.detail || 'An error occurred',
            status,
            data.detail,
          );
      }
    }

    // Network errors (no response)
    if (error.request) {
      return new ApiError(
        'Network Error: Could not connect to the server. Please make sure the backend is running.',
        0,
      );
    }

    return new ApiError(error.message || 'Network error', 0);
  }

  /**
   * Generic request method.
   */
  public async request<T>(
    method: 'GET' | 'POST' | 'PUT' | 'DELETE',
    url: string,
    data?: unknown,
  ): Promise<T> {
    try {
      const response = await this.axiosInstance.request<T>({
        method,
        url,
        data,
      });
      return response.data;
    } catch (error) {
      throw error;
    }
  }
}

