/**
 * API client setup and configuration.
 */
import { ExpenseSettlementClient } from '@client-lib/index';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

export const apiClient = new ExpenseSettlementClient(API_BASE_URL);

// Load token from localStorage on initialization
const savedToken = localStorage.getItem('auth_token');
if (savedToken) {
  apiClient.setToken(savedToken);
}

// Helper to save token
export const saveToken = (token: string): void => {
  localStorage.setItem('auth_token', token);
  apiClient.setToken(token);
};

// Helper to clear token
export const clearToken = (): void => {
  localStorage.removeItem('auth_token');
  apiClient.clearToken();
};

