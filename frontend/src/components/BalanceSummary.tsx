/**
 * Balance summary component showing amounts owed between members.
 */
import React from 'react';
import { useTranslation } from 'react-i18next';
import { useBalance } from '../hooks/useExpenses';
import { useGroup } from '../hooks/useGroups';

interface BalanceSummaryProps {
  groupId: number;
}

const BalanceSummary: React.FC<BalanceSummaryProps> = ({ groupId }) => {
  const { t } = useTranslation();
  const { data: balance, isLoading, error } = useBalance(groupId);
  const { data: group } = useGroup(groupId);

  if (isLoading) {
    return <div className="text-center py-8">{t('balance.loading')}</div>;
  }

  if (error) {
    return (
      <div className="text-red-600 py-8">
        Error loading balance: {(error as Error).message}
      </div>
    );
  }

  if (!balance || !group) {
    return <div className="text-center py-8">No balance data available</div>;
  }

  // Create a map of user IDs to usernames
  const userIdToUsername: Record<number, string> = {};
  group.members.forEach((member) => {
    userIdToUsername[member.user_id] = member.user.username;
  });

  // Collect all balances grouped by currency
  const allBalances: Array<{
    debtor: string;
    creditor: string;
    amount: number;
    currency: string;
  }> = [];

  balance.balances.forEach((balanceSummary) => {
    Object.entries(balanceSummary.balances_by_currency).forEach(
      ([currency, balances]) => {
        Object.entries(balances).forEach(([creditorId, amountStr]) => {
          const creditorIdNum = parseInt(creditorId, 10);
          const amount = parseFloat(amountStr);
          if (amount > 0.01) {
            // Only show if amount is significant
            allBalances.push({
              debtor: balanceSummary.username,
              creditor: userIdToUsername[creditorIdNum] || `User ${creditorIdNum}`,
              amount,
              currency,
            });
          }
        });
      },
    );
  });

  if (allBalances.length === 0) {
    return (
      <div className="bg-white rounded-lg shadow p-6 text-center">
        <p className="text-gray-500">{t('balance.allSettled')}</p>
      </div>
    );
  }

  // Group balances by currency for better display
  const balancesByCurrency: Record<string, typeof allBalances> = {};
  allBalances.forEach((balance) => {
    if (!balancesByCurrency[balance.currency]) {
      balancesByCurrency[balance.currency] = [];
    }
    balancesByCurrency[balance.currency].push(balance);
  });

  return (
    <div>
      <h2 className="text-xl font-semibold mb-4">{t('balance.title')}</h2>
      {Object.entries(balancesByCurrency).map(([currency, balances]) => (
        <div key={currency} className="mb-6">
          <h3 className="text-lg font-medium text-gray-700 mb-2">{currency}</h3>
          <div className="bg-white shadow overflow-hidden sm:rounded-md">
            <ul className="divide-y divide-gray-200">
              {balances.map((balanceItem, index) => (
                <li key={index} className="px-6 py-4">
                  <div className="flex items-center justify-between">
                    <p className="text-sm text-gray-900">
                      {t('balance.owes', {
                        debtor: balanceItem.debtor,
                        creditor: balanceItem.creditor,
                      })}
                    </p>
                    <p className="text-sm font-semibold text-gray-900">
                      {currency} {balanceItem.amount.toFixed(2)}
                    </p>
                  </div>
                </li>
              ))}
            </ul>
          </div>
        </div>
      ))}
    </div>
  );
};

export default BalanceSummary;

