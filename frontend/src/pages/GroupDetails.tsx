/**
 * Group details page with expenses and balance tabs.
 */
import React, { useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { Navbar } from '../components/Navbar';
import { AddMemberModal } from '../components/AddMemberModal';
import { useGroup } from '../hooks/useGroups';
import { useAuthContext } from '../contexts/AuthContext';
import ExpenseList from '../components/ExpenseList';
import BalanceSummary from '../components/BalanceSummary';

const GroupDetails: React.FC = () => {
  const { t } = useTranslation();
  const { groupId } = useParams<{ groupId: string }>();
  const groupIdNum = groupId ? parseInt(groupId, 10) : undefined;
  const { data: group, isLoading, error } = useGroup(groupIdNum);
  const { user } = useAuthContext();
  const [showAddMemberModal, setShowAddMemberModal] = useState(false);
  const [activeTab, setActiveTab] = useState<'expenses' | 'balance' | 'members'>('expenses');

  const isAdmin = group?.members.find(
    (m) => m.user_id === user?.id && m.role === 'admin',
  );

  if (isLoading) {
    return (
      <div>
        <Navbar />
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <div className="text-center">{t('common.loading')}</div>
        </div>
      </div>
    );
  }

  if (error || !group) {
    return (
      <div>
        <Navbar />
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <div className="text-red-600">
            Error loading group: {(error as Error)?.message || 'Group not found'}
          </div>
          <Link to="/groups" className="text-indigo-600 hover:text-indigo-500">
            {t('groupDetails.backToGroups')}
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div>
      <Navbar />
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="mb-6">
          <Link
            to="/groups"
            className="text-indigo-600 hover:text-indigo-500 mb-4 inline-block"
          >
            ← {t('groupDetails.backToGroups')}
          </Link>
          <h1 className="text-3xl font-bold text-gray-900">{group.name}</h1>
          {group.description && (
            <p className="text-gray-600 mt-2">{group.description}</p>
          )}
        </div>

        {/* Tabs */}
        <div className="border-b border-gray-200 mb-6">
          <nav className="-mb-px flex space-x-8">
            <button
              onClick={() => setActiveTab('expenses')}
              className={`${
                activeTab === 'expenses'
                  ? 'border-indigo-500 text-indigo-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              } whitespace-nowrap py-4 px-1 border-b-2 font-medium text-sm`}
            >
              {t('groupDetails.expenses')}
            </button>
            <button
              onClick={() => setActiveTab('balance')}
              className={`${
                activeTab === 'balance'
                  ? 'border-indigo-500 text-indigo-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              } whitespace-nowrap py-4 px-1 border-b-2 font-medium text-sm`}
            >
              {t('groupDetails.balance')}
            </button>
            <button
              onClick={() => setActiveTab('members')}
              className={`${
                activeTab === 'members'
                  ? 'border-indigo-500 text-indigo-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              } whitespace-nowrap py-4 px-1 border-b-2 font-medium text-sm`}
            >
              {t('groupDetails.members')} ({group.members.length})
            </button>
          </nav>
        </div>

        {/* Tab Content */}
        {activeTab === 'expenses' && groupIdNum && (
          <ExpenseList groupId={groupIdNum} />
        )}

        {activeTab === 'balance' && groupIdNum && (
          <BalanceSummary groupId={groupIdNum} />
        )}

        {activeTab === 'members' && (
          <div>
            <div className="flex justify-between items-center mb-4">
              <h2 className="text-xl font-semibold">{t('groupDetails.members')}</h2>
              {isAdmin && (
                <button
                  onClick={() => setShowAddMemberModal(true)}
                  className="bg-indigo-600 hover:bg-indigo-700 text-white px-4 py-2 rounded-md text-sm font-medium"
                >
                  {t('groupDetails.addMember')}
                </button>
              )}
            </div>
            <div className="bg-white shadow overflow-hidden sm:rounded-md">
              <ul className="divide-y divide-gray-200">
                {group.members.map((member) => (
                  <li key={member.id} className="px-6 py-4">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm font-medium text-gray-900">
                          {member.user.username}
                        </p>
                        <p className="text-sm text-gray-500">{member.user.email}</p>
                      </div>
                      <span
                        className={`px-2 py-1 text-xs font-semibold rounded-full ${
                          member.role === 'admin'
                            ? 'bg-indigo-100 text-indigo-800'
                            : 'bg-gray-100 text-gray-800'
                        }`}
                      >
                        {t(`roles.${member.role}`)}
                      </span>
                    </div>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        )}

        {showAddMemberModal && groupIdNum && (
          <AddMemberModal
            groupId={groupIdNum}
            onClose={() => setShowAddMemberModal(false)}
            onSuccess={() => setShowAddMemberModal(false)}
          />
        )}
      </div>
    </div>
  );
};

export default GroupDetails;

