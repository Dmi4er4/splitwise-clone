/**
 * Tests for useExpenses hooks.
 */
import { ReactNode } from 'react';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import { renderHook, waitFor } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { useExpenses, useExpense, useCreateExpense, useUpdateExpense, useBalance } from '../../hooks/useExpenses';
import { apiClient } from '../../lib/apiClient';

// Mock the API client
vi.mock('../../lib/apiClient', () => ({
  apiClient: {
    expenses: {
      getExpenses: vi.fn(),
      getExpense: vi.fn(),
      createExpense: vi.fn(),
      updateExpense: vi.fn(),
      getBalance: vi.fn(),
    },
  },
}));

const createWrapper = () => {
  const queryClient = new QueryClient({
    defaultOptions: {
      queries: { retry: false },
    },
  });

  return ({ children }: { children: ReactNode }) => (
    <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>
  );
};

describe('useExpenses', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('fetches expenses successfully', async () => {
    const mockExpenses = [
      {
        id: 1,
        group_id: 1,
        paid_by_user_id: 1,
        amount: '100.00',
        currency: 'USD',
        description: 'Test Expense',
        expense_date: '2024-01-15',
        created_at: '2024-01-15T00:00:00Z',
        updated_at: '2024-01-15T00:00:00Z',
        paid_by_user: {
          id: 1,
          username: 'testuser',
          email: 'test@example.com',
          full_name: null,
          created_at: '2024-01-15T00:00:00Z',
          updated_at: '2024-01-15T00:00:00Z',
        },
        splits: [],
      },
    ];

    vi.mocked(apiClient.expenses.getExpenses).mockResolvedValue(mockExpenses);

    const { result } = renderHook(() => useExpenses(1, 1, 20), {
      wrapper: createWrapper(),
    });

    await waitFor(() => {
      expect(result.current.isSuccess).toBe(true);
    });

    expect(result.current.data).toEqual(mockExpenses);
    expect(apiClient.expenses.getExpenses).toHaveBeenCalledWith(1, 1, 20);
  });

  it('handles error when fetching expenses fails', async () => {
    vi.mocked(apiClient.expenses.getExpenses).mockRejectedValue(new Error('Failed to fetch'));

    const { result } = renderHook(() => useExpenses(1, 1, 20), {
      wrapper: createWrapper(),
    });

    await waitFor(() => {
      expect(result.current.isError).toBe(true);
    });

    expect(result.current.error).toBeTruthy();
  });
});

describe('useExpense', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('fetches single expense successfully', async () => {
    const mockExpense = {
      id: 1,
      group_id: 1,
      paid_by_user_id: 1,
      amount: '100.00',
      currency: 'USD',
      description: 'Test Expense',
      expense_date: '2024-01-15',
      created_at: '2024-01-15T00:00:00Z',
      updated_at: '2024-01-15T00:00:00Z',
      paid_by_user: {
        id: 1,
        username: 'testuser',
        email: 'test@example.com',
        full_name: null,
        created_at: '2024-01-15T00:00:00Z',
        updated_at: '2024-01-15T00:00:00Z',
      },
      splits: [],
    };

    vi.mocked(apiClient.expenses.getExpense).mockResolvedValue(mockExpense);

    const { result } = renderHook(() => useExpense(1, 1), {
      wrapper: createWrapper(),
    });

    await waitFor(() => {
      expect(result.current.isSuccess).toBe(true);
    });

    expect(result.current.data).toEqual(mockExpense);
    expect(apiClient.expenses.getExpense).toHaveBeenCalledWith(1, 1);
  });

  it('does not fetch when expenseId is undefined', () => {
    const { result } = renderHook(() => useExpense(1, undefined), {
      wrapper: createWrapper(),
    });

    expect(result.current.isFetching).toBe(false);
    expect(apiClient.expenses.getExpense).not.toHaveBeenCalled();
  });
});

describe('useCreateExpense', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('creates expense successfully', async () => {
    const mockExpense = {
      id: 1,
      group_id: 1,
      paid_by_user_id: 1,
      amount: '100.00',
      currency: 'USD',
      description: 'Test Expense',
      expense_date: '2024-01-15',
      created_at: '2024-01-15T00:00:00Z',
      updated_at: '2024-01-15T00:00:00Z',
      paid_by_user: {
        id: 1,
        username: 'testuser',
        email: 'test@example.com',
        full_name: null,
        created_at: '2024-01-15T00:00:00Z',
        updated_at: '2024-01-15T00:00:00Z',
      },
      splits: [],
    };

    vi.mocked(apiClient.expenses.createExpense).mockResolvedValue(mockExpense);

    const { result } = renderHook(() => useCreateExpense(), {
      wrapper: createWrapper(),
    });

    const expenseData = {
      amount: '100.00',
      currency: 'USD',
      description: 'Test Expense',
      expense_date: '2024-01-15',
      split_type: 'equal' as const,
    };

    result.current.mutate({ groupId: 1, data: expenseData });

    await waitFor(() => {
      expect(result.current.isSuccess).toBe(true);
    });

    expect(apiClient.expenses.createExpense).toHaveBeenCalledWith(1, expenseData);
  });
});

describe('useUpdateExpense', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('updates expense successfully', async () => {
    const mockExpense = {
      id: 1,
      group_id: 1,
      paid_by_user_id: 1,
      amount: '200.00',
      currency: 'USD',
      description: 'Updated Expense',
      expense_date: '2024-01-15',
      created_at: '2024-01-15T00:00:00Z',
      updated_at: '2024-01-15T00:00:00Z',
      paid_by_user: {
        id: 1,
        username: 'testuser',
        email: 'test@example.com',
        full_name: null,
        created_at: '2024-01-15T00:00:00Z',
        updated_at: '2024-01-15T00:00:00Z',
      },
      splits: [],
    };

    vi.mocked(apiClient.expenses.updateExpense).mockResolvedValue(mockExpense);

    const { result } = renderHook(() => useUpdateExpense(), {
      wrapper: createWrapper(),
    });

    const expenseData = {
      amount: '200.00',
      currency: 'USD',
      description: 'Updated Expense',
      expense_date: '2024-01-15',
      split_type: 'equal' as const,
    };

    result.current.mutate({ groupId: 1, expenseId: 1, data: expenseData });

    await waitFor(() => {
      expect(result.current.isSuccess).toBe(true);
    });

    expect(apiClient.expenses.updateExpense).toHaveBeenCalledWith(1, 1, expenseData);
  });
});

describe('useBalance', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('fetches balance successfully', async () => {
    const mockBalance = {
      group_id: 1,
      balances: [
        {
          user_id: 2,
          username: 'user2',
          balances_by_currency: {
            USD: {
              1: '50.00',
            },
          },
        },
      ],
    };

    vi.mocked(apiClient.expenses.getBalance).mockResolvedValue(mockBalance);

    const { result } = renderHook(() => useBalance(1), {
      wrapper: createWrapper(),
    });

    await waitFor(() => {
      expect(result.current.isSuccess).toBe(true);
    });

    expect(result.current.data).toEqual(mockBalance);
    expect(apiClient.expenses.getBalance).toHaveBeenCalledWith(1);
  });
});

