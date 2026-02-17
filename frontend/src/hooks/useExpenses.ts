/**
 * Expenses hooks using TanStack Query.
 */
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { apiClient } from '../lib/apiClient';
import { Expense, ExpenseCreate, ExpenseUpdate, GroupBalance } from '@client-lib/types';

export const useExpenses = (groupId: number, page: number = 1, limit: number = 20) => {
  return useQuery<Expense[]>({
    queryKey: ['expenses', groupId, page, limit],
    queryFn: () => apiClient.expenses.getExpenses(groupId, page, limit),
  });
};

export const useExpense = (groupId: number, expenseId: number | undefined) => {
  return useQuery<Expense>({
    queryKey: ['expenses', groupId, expenseId],
    queryFn: () => apiClient.expenses.getExpense(groupId, expenseId!),
    enabled: !!expenseId,
  });
};

export const useCreateExpense = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ groupId, data }: { groupId: number; data: ExpenseCreate }) =>
      apiClient.expenses.createExpense(groupId, data),
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: ['expenses', variables.groupId] });
      queryClient.invalidateQueries({ queryKey: ['balance', variables.groupId] });
    },
  });
};

export const useUpdateExpense = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({
      groupId,
      expenseId,
      data,
    }: {
      groupId: number;
      expenseId: number;
      data: ExpenseUpdate;
    }) => apiClient.expenses.updateExpense(groupId, expenseId, data),
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: ['expenses', variables.groupId] });
      queryClient.invalidateQueries({ queryKey: ['balance', variables.groupId] });
      queryClient.invalidateQueries({
        queryKey: ['expenses', variables.groupId, variables.expenseId],
      });
    },
  });
};

export const useBalance = (groupId: number) => {
  return useQuery<GroupBalance>({
    queryKey: ['balance', groupId],
    queryFn: () => apiClient.expenses.getBalance(groupId),
  });
};

