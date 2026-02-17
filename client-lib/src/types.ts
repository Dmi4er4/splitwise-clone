/**
 * Type definitions matching backend Pydantic schemas.
 */

export interface User {
  id: number;
  username: string;
  email: string;
  full_name?: string | null;
  created_at: string;
  updated_at: string;
}

export interface UserCreate {
  username: string;
  email: string;
  password: string;
  full_name?: string | null;
}

export interface UserUpdate {
  email?: string | null;
  full_name?: string | null;
}

export interface UserLogin {
  username: string;
  password: string;
}

export interface Token {
  access_token: string;
  token_type: string;
}

export interface Group {
  id: number;
  name: string;
  description?: string | null;
  created_by: number;
  created_at: string;
  updated_at: string;
  members: GroupMember[];
}

export interface GroupCreate {
  name: string;
  description?: string | null;
}

export interface GroupUpdate {
  name?: string;
  description?: string | null;
}

export interface GroupMember {
  id: number;
  user_id: number;
  group_id: number;
  role: string;
  joined_at: string;
  user: User;
}

export interface GroupMemberAdd {
  user_id?: number | null;
  username?: string | null;
  email?: string | null;
}

export interface Expense {
  id: number;
  group_id: number;
  paid_by_user_id: number;
  amount: string; // Decimal as string
  currency: string; // ISO 4217 currency code (e.g., 'USD', 'EUR', 'RUB')
  description: string;
  expense_date: string; // ISO date string
  created_at: string;
  updated_at: string;
  paid_by_user: User;
  splits: ExpenseSplit[];
}

export interface ExpenseCreate {
  amount: string; // Decimal as string
  currency?: string; // ISO 4217 currency code (default: 'USD')
  description: string;
  expense_date: string; // ISO date string
  split_type: 'equal' | 'custom';
  splits?: ExpenseSplitCreate[] | null;
  paid_by_user_id?: number | null; // Optional: if not provided, uses current user
}

export interface ExpenseUpdate extends ExpenseCreate {
  // Same structure as ExpenseCreate for updating expenses
}

export interface ExpenseSplitCreate {
  user_id: number;
  amount_owed?: string | null; // Decimal as string (optional if percentage is provided)
  percentage?: string | null; // Percentage as string 0-100 (optional if amount_owed is provided)
}

export interface ExpenseSplit {
  id: number;
  expense_id: number;
  user_id: number;
  amount_owed: string; // Decimal as string
  is_settled: boolean;
  user: User;
}

export interface BalanceSummary {
  user_id: number;
  username: string;
  balances_by_currency: Record<string, Record<number, string>>; // {currency: {owed_to_user_id: amount}}
}

export interface GroupBalance {
  group_id: number;
  balances: BalanceSummary[];
}

