/**
 * Create expense modal component.
 */
import React, { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { useCreateExpense } from '../hooks/useExpenses';
import { useGroup } from '../hooks/useGroups';
import { useAuthContext } from '../contexts/AuthContext';
import { ExpenseCreate, ExpenseSplitCreate } from '@client-lib/types';

interface CreateExpenseModalProps {
  groupId: number;
  onClose: () => void;
  onSuccess: () => void;
}

export const CreateExpenseModal: React.FC<CreateExpenseModalProps> = ({
  groupId,
  onClose,
  onSuccess,
}) => {
  const { t } = useTranslation();
  const { data: group } = useGroup(groupId);
  const { user: currentUser } = useAuthContext();
  const [amount, setAmount] = useState('');
  const [currency, setCurrency] = useState('USD');
  const [description, setDescription] = useState('');
  const [expenseDate, setExpenseDate] = useState(
    new Date().toISOString().split('T')[0],
  );
  const [paidByUserId, setPaidByUserId] = useState<number | null>(null);
  const [splitType, setSplitType] = useState<'equal' | 'custom'>('equal');
  const [customSplits, setCustomSplits] = useState<Record<number, string>>({});
  const [splitMode, setSplitMode] = useState<'amount' | 'percentage'>('amount'); // Mode for all splits
  const [error, setError] = useState('');
  const createExpense = useCreateExpense();

  // Set default paid_by to current user when group loads
  useEffect(() => {
    if (group && currentUser && paidByUserId === null) {
      // Find current user in group members
      const currentUserMember = group.members.find(
        (m) => m.user_id === currentUser.id,
      );
      if (currentUserMember) {
        setPaidByUserId(currentUser.id);
      } else if (group.members.length > 0) {
        // Fallback to first member if current user not found
        setPaidByUserId(group.members[0].user_id);
      }
    }
  }, [group, currentUser, paidByUserId]);

  // Initialize custom splits when group loads
  useEffect(() => {
    if (group && splitType === 'custom') {
      const splits: Record<number, string> = {};
      group.members.forEach((member) => {
        splits[member.user_id] = '';
      });
      setCustomSplits(splits);
    }
  }, [group, splitType]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');

    const amountNum = parseFloat(amount);
    if (isNaN(amountNum) || amountNum <= 0) {
      setError('Amount must be greater than 0');
      return;
    }

    try {
      const data: ExpenseCreate = {
        amount: amountNum.toFixed(2),
        currency: currency,
        description: description.trim(),
        expense_date: expenseDate,
        split_type: splitType,
        paid_by_user_id: paidByUserId || undefined,
      };

      if (splitType === 'custom') {
        // Validate custom splits
        const splits: ExpenseSplitCreate[] = [];
        let total = 0;
        let totalPercentage = 0;

        for (const [userId, valueStr] of Object.entries(customSplits)) {
          const value = parseFloat(valueStr);
          if (isNaN(value) || value < 0) {
            setError(`Invalid value for user ${userId}`);
            return;
          }

          if (splitMode === 'percentage') {
            if (value > 100) {
              setError(`Percentage cannot exceed 100% for user ${userId}`);
              return;
            }
            splits.push({
              user_id: parseInt(userId, 10),
              percentage: value.toFixed(2),
            });
            totalPercentage += value;
          } else {
            splits.push({
              user_id: parseInt(userId, 10),
              amount_owed: value.toFixed(2),
            });
            total += value;
          }
        }

        // Validate based on mode
        if (splitMode === 'percentage') {
          if (Math.abs(totalPercentage - 100) > 0.01) {
            setError(`Percentages sum (${totalPercentage.toFixed(2)}%) must equal 100%`);
            return;
          }
        } else {
          if (Math.abs(total - amountNum) > 0.01) {
            setError(`Splits sum (${total.toFixed(2)}) must equal expense amount (${amountNum.toFixed(2)})`);
            return;
          }
        }

        data.splits = splits;
      }

      await createExpense.mutateAsync({ groupId, data });
      onSuccess();
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Failed to create expense');
    }
  };

  if (!group) {
    return null;
  }

  return (
    <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
      <div className="relative top-10 mx-auto p-5 border w-full max-w-2xl shadow-lg rounded-md bg-white my-10">
        <div className="mt-3">
          <h3 className="text-lg font-medium text-gray-900 mb-4">{t('createExpense.title')}</h3>
          {error && (
            <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded mb-4">
              {error}
            </div>
          )}
          <form onSubmit={handleSubmit}>
            <div className="mb-4">
              <label htmlFor="amount" className="block text-sm font-medium text-gray-700 mb-1">
                {t('createExpense.amount')} *
              </label>
              <div className="flex gap-2">
                <input
                  id="amount"
                  type="number"
                  step="0.01"
                  min="0.01"
                  required
                  className="flex-1 px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
                  value={amount}
                  onChange={(e) => setAmount(e.target.value)}
                />
                <select
                  id="currency"
                  className="px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 bg-white"
                  value={currency}
                  onChange={(e) => setCurrency(e.target.value)}
                >
                  <option value="USD">USD</option>
                  <option value="EUR">EUR</option>
                  <option value="GBP">GBP</option>
                  <option value="RUB">RUB</option>
                  <option value="JPY">JPY</option>
                  <option value="CNY">CNY</option>
                  <option value="CAD">CAD</option>
                  <option value="AUD">AUD</option>
                  <option value="CHF">CHF</option>
                  <option value="INR">INR</option>
                  <option value="BRL">BRL</option>
                  <option value="MXN">MXN</option>
                  <option value="KRW">KRW</option>
                  <option value="SGD">SGD</option>
                  <option value="HKD">HKD</option>
                  <option value="NOK">NOK</option>
                  <option value="SEK">SEK</option>
                  <option value="DKK">DKK</option>
                  <option value="PLN">PLN</option>
                  <option value="TRY">TRY</option>
                </select>
              </div>
            </div>
            <div className="mb-4">
              <label
                htmlFor="description"
                className="block text-sm font-medium text-gray-700 mb-1"
              >
                {t('createExpense.description')} *
              </label>
              <input
                id="description"
                type="text"
                required
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
                value={description}
                onChange={(e) => setDescription(e.target.value)}
              />
            </div>
            <div className="mb-4">
              <label htmlFor="expenseDate" className="block text-sm font-medium text-gray-700 mb-1">
                {t('createExpense.date')} *
              </label>
              <input
                id="expenseDate"
                type="date"
                required
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
                value={expenseDate}
                onChange={(e) => setExpenseDate(e.target.value)}
              />
            </div>
            {group && (
              <div className="mb-4">
                <label htmlFor="paidBy" className="block text-sm font-medium text-gray-700 mb-1">
                  {t('createExpense.paidBy')} *
                </label>
                <select
                  id="paidBy"
                  required
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
                  value={paidByUserId || ''}
                  onChange={(e) => setPaidByUserId(parseInt(e.target.value, 10))}
                >
                  {group.members.map((member) => (
                    <option key={member.user_id} value={member.user_id}>
                      {member.user.username}
                    </option>
                  ))}
                </select>
              </div>
            )}
            <div className="mb-4">
              <label className="block text-sm font-medium text-gray-700 mb-2">
                {t('createExpense.splitType')} *
              </label>
              <div className="flex space-x-4">
                <label className="flex items-center">
                  <input
                    type="radio"
                    value="equal"
                    checked={splitType === 'equal'}
                    onChange={(e) => setSplitType(e.target.value as 'equal' | 'custom')}
                    className="mr-2"
                  />
                  {t('createExpense.equalSplit')}
                </label>
                <label className="flex items-center">
                  <input
                    type="radio"
                    value="custom"
                    checked={splitType === 'custom'}
                    onChange={(e) => setSplitType(e.target.value as 'equal' | 'custom')}
                    className="mr-2"
                  />
                  {t('createExpense.customSplit')}
                </label>
              </div>
            </div>

            {splitType === 'custom' && (
              <div className="mb-4">
                <div className="flex justify-between items-center mb-2">
                  <label className="block text-sm font-medium text-gray-700">
                    {t('createExpense.customSplits')} *
                  </label>
                  <div className="flex space-x-4 text-sm">
                    <label className="flex items-center">
                      <input
                        type="radio"
                        value="amount"
                        checked={splitMode === 'amount'}
                        onChange={(e) => {
                          setSplitMode(e.target.value as 'amount' | 'percentage');
                          // Clear splits when switching mode
                          const splits: Record<number, string> = {};
                          group?.members.forEach((member) => {
                            splits[member.user_id] = '';
                          });
                          setCustomSplits(splits);
                        }}
                        className="mr-1"
                      />
                      {t('createExpense.amountMode')}
                    </label>
                    <label className="flex items-center">
                      <input
                        type="radio"
                        value="percentage"
                        checked={splitMode === 'percentage'}
                        onChange={(e) => {
                          setSplitMode(e.target.value as 'amount' | 'percentage');
                          // Clear splits when switching mode
                          const splits: Record<number, string> = {};
                          group?.members.forEach((member) => {
                            splits[member.user_id] = '';
                          });
                          setCustomSplits(splits);
                        }}
                        className="mr-1"
                      />
                      {t('createExpense.percentageMode')}
                    </label>
                  </div>
                </div>
                <div className="space-y-2 max-h-60 overflow-y-auto">
                  {group.members.map((member) => (
                    <div key={member.user_id} className="flex items-center space-x-2">
                      <span className="w-32 text-sm text-gray-700">
                        {member.user.username}:
                      </span>
                      <input
                        type="number"
                        step="0.01"
                        min="0"
                        max={splitMode === 'percentage' ? '100' : undefined}
                        placeholder={splitMode === 'percentage' ? '%' : currency}
                        className="flex-1 px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
                        value={customSplits[member.user_id] || ''}
                        onChange={(e) =>
                          setCustomSplits({
                            ...customSplits,
                            [member.user_id]: e.target.value,
                          })
                        }
                      />
                      {splitMode === 'percentage' && amount && customSplits[member.user_id] && (
                        <span className="text-sm text-gray-500 w-24 text-right">
                          = {currency} {((parseFloat(amount) * parseFloat(customSplits[member.user_id])) / 100).toFixed(2)}
                        </span>
                      )}
                    </div>
                  ))}
                  {splitMode === 'percentage' && (
                    <div className="text-xs text-gray-500 mt-2">
                      {t('createExpense.total')}: {Object.values(customSplits).reduce((sum, val) => sum + (parseFloat(val) || 0), 0).toFixed(2)}%
                    </div>
                  )}
                  {splitMode === 'amount' && (
                    <div className="text-xs text-gray-500 mt-2">
                      {t('createExpense.total')}: {currency} {Object.values(customSplits).reduce((sum, val) => sum + (parseFloat(val) || 0), 0).toFixed(2)}
                    </div>
                  )}
                </div>
              </div>
            )}

            <div className="flex justify-end space-x-3">
              <button
                type="button"
                onClick={onClose}
                className="px-4 py-2 bg-gray-200 text-gray-700 rounded-md hover:bg-gray-300"
              >
                {t('createExpense.cancel')}
              </button>
              <button
                type="submit"
                disabled={createExpense.isPending}
                className="px-4 py-2 bg-indigo-600 text-white rounded-md hover:bg-indigo-700 disabled:opacity-50"
              >
                {createExpense.isPending ? t('createExpense.creating') : t('createExpense.create')}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
};

