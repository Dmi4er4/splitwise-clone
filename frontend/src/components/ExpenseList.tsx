/**
 * Expense list component with pagination.
 */
import React, { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { CreateExpenseModal } from './CreateExpenseModal';
import { EditExpenseModal } from './EditExpenseModal';
import { useExpenses } from '../hooks/useExpenses';

interface ExpenseListProps {
  groupId: number;
}

const ExpenseList: React.FC<ExpenseListProps> = ({ groupId }) => {
  const { t } = useTranslation();
  const [page, setPage] = useState(1);
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [editingExpenseId, setEditingExpenseId] = useState<number | null>(null);
  const { data: expenses, isLoading, error } = useExpenses(groupId, page, 20);

  if (isLoading) {
    return <div className="text-center py-8">{t('common.loading')}</div>;
  }

  if (error) {
    return (
      <div className="text-red-600 py-8">
        Error loading expenses: {(error as Error).message}
      </div>
    );
  }

  return (
    <div>
      <div className="flex justify-between items-center mb-4">
        <h2 className="text-xl font-semibold">{t('expenses.title')}</h2>
        <button
          onClick={() => setShowCreateModal(true)}
          className="bg-indigo-600 hover:bg-indigo-700 text-white px-4 py-2 rounded-md text-sm font-medium"
        >
          {t('expenses.addExpense')}
        </button>
      </div>

      {expenses && expenses.length === 0 ? (
        <div className="text-center py-12 bg-white rounded-lg shadow">
          <p className="text-gray-500 mb-4">{t('expenses.noExpenses')}</p>
          <button
            onClick={() => setShowCreateModal(true)}
            className="bg-indigo-600 hover:bg-indigo-700 text-white px-4 py-2 rounded-md text-sm font-medium"
          >
            {t('expenses.addFirst')}
          </button>
        </div>
      ) : (
        <div className="bg-white shadow overflow-hidden sm:rounded-md">
          <ul className="divide-y divide-gray-200">
            {expenses?.map((expense) => (
              <li key={expense.id} className="px-6 py-4">
                <div className="flex items-center justify-between">
                  <div className="flex-1">
                    <div className="flex items-center justify-between">
                      <p className="text-sm font-medium text-gray-900">
                        {expense.description}
                      </p>
                      <div className="flex items-center gap-2">
                        <p className="text-sm font-semibold text-gray-900">
                          {expense.currency} {parseFloat(expense.amount).toFixed(2)}
                        </p>
                        <button
                          onClick={() => setEditingExpenseId(expense.id)}
                          className="text-indigo-600 hover:text-indigo-800 text-sm font-medium"
                          title={t('common.edit') || 'Edit'}
                        >
                          {t('common.edit') || 'Edit'}
                        </button>
                      </div>
                    </div>
                    <p className="text-sm text-gray-500 mt-1">
                      {t('expenses.paidBy', {
                        username: expense.paid_by_user.username,
                        date: new Date(expense.expense_date).toLocaleDateString(),
                      })}
                    </p>
                    <div className="mt-2">
                      <p className="text-xs text-gray-500">{t('expenses.splits')}</p>
                      <div className="flex flex-wrap gap-2 mt-1">
                        {expense.splits.map((split) => (
                          <span
                            key={split.id}
                            className="inline-flex items-center px-2 py-1 rounded-md text-xs font-medium bg-gray-100 text-gray-800"
                          >
                            {split.user.username}: {expense.currency} {parseFloat(split.amount_owed).toFixed(2)}
                          </span>
                        ))}
                      </div>
                    </div>
                  </div>
                </div>
              </li>
            ))}
          </ul>
        </div>
      )}

      {expenses && expenses.length > 0 && (
        <div className="mt-4 flex justify-center space-x-2">
          <button
            onClick={() => setPage((p) => Math.max(1, p - 1))}
            disabled={page === 1}
            className="px-4 py-2 bg-gray-200 text-gray-700 rounded-md hover:bg-gray-300 disabled:opacity-50"
          >
            {t('expenses.previous')}
          </button>
          <span className="px-4 py-2 text-gray-700">{t('expenses.page', { page })}</span>
          <button
            onClick={() => setPage((p) => p + 1)}
            disabled={expenses.length < 20}
            className="px-4 py-2 bg-gray-200 text-gray-700 rounded-md hover:bg-gray-300 disabled:opacity-50"
          >
            {t('expenses.next')}
          </button>
        </div>
      )}

      {showCreateModal && (
        <CreateExpenseModal
          groupId={groupId}
          onClose={() => setShowCreateModal(false)}
          onSuccess={() => {
            setShowCreateModal(false);
            setPage(1);
          }}
        />
      )}

      {editingExpenseId && (
        <EditExpenseModal
          groupId={groupId}
          expenseId={editingExpenseId}
          onClose={() => setEditingExpenseId(null)}
          onSuccess={() => {
            setEditingExpenseId(null);
            setPage(1);
          }}
        />
      )}
    </div>
  );
};

export default ExpenseList;

