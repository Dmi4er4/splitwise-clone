/**
 * Expenses API methods.
 */
import { ExpenseSettlementClient } from '../client';
import { Expense, ExpenseCreate, ExpenseUpdate, GroupBalance } from '../types';

export class ExpensesAPI {
  constructor(private client: ExpenseSettlementClient) {}

  /**
   * Create an expense for a group.
   */
  async createExpense(groupId: number, data: ExpenseCreate): Promise<Expense> {
    return this.client.request<Expense>(
      'POST',
      `/api/groups/${groupId}/expenses`,
      data,
    );
  }

  /**
   * Get expense history for a group.
   */
  async getExpenses(
    groupId: number,
    page?: number,
    limit?: number,
  ): Promise<Expense[]> {
    const params = new URLSearchParams();
    if (page !== undefined) params.append('page', page.toString());
    if (limit !== undefined) params.append('limit', limit.toString());

    const queryString = params.toString();
    const url = `/api/groups/${groupId}/expenses${queryString ? `?${queryString}` : ''}`;

    return this.client.request<Expense[]>('GET', url);
  }

  /**
   * Get expense details.
   */
  async getExpense(groupId: number, expenseId: number): Promise<Expense> {
    return this.client.request<Expense>(
      'GET',
      `/api/groups/${groupId}/expenses/${expenseId}`,
    );
  }

  /**
   * Update an expense for a group.
   */
  async updateExpense(
    groupId: number,
    expenseId: number,
    data: ExpenseUpdate,
  ): Promise<Expense> {
    return this.client.request<Expense>(
      'PUT',
      `/api/groups/${groupId}/expenses/${expenseId}`,
      data,
    );
  }

  /**
   * Get balance summary for a group.
   */
  async getBalance(groupId: number): Promise<GroupBalance> {
    return this.client.request<GroupBalance>(
      'GET',
      `/api/groups/${groupId}/balance`,
    );
  }
}

