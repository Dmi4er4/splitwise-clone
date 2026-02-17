/**
 * Add member modal component.
 */
import React, { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { useAddMember } from '../hooks/useGroups';
import { GroupMemberAdd } from '@client-lib/types';

interface AddMemberModalProps {
  groupId: number;
  onClose: () => void;
  onSuccess: () => void;
}

export const AddMemberModal: React.FC<AddMemberModalProps> = ({
  groupId,
  onClose,
  onSuccess,
}) => {
  const { t } = useTranslation();
  const [username, setUsername] = useState('');
  const [email, setEmail] = useState('');
  const [error, setError] = useState('');
  const addMember = useAddMember();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');

    if (!username.trim() && !email.trim()) {
      setError('Please provide either username or email');
      return;
    }

    try {
      const data: GroupMemberAdd = {
        username: username.trim() || null,
        email: email.trim() || null,
      };
      await addMember.mutateAsync({ groupId, data });
      onSuccess();
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Failed to add member');
    }
  };

  return (
    <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
      <div className="relative top-20 mx-auto p-5 border w-96 shadow-lg rounded-md bg-white">
        <div className="mt-3">
          <h3 className="text-lg font-medium text-gray-900 mb-4">{t('addMember.title')}</h3>
          {error && (
            <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded mb-4">
              {error}
            </div>
          )}
          <form onSubmit={handleSubmit}>
            <div className="mb-4">
              <label htmlFor="username" className="block text-sm font-medium text-gray-700 mb-1">
                {t('addMember.usernameOrEmail')}
              </label>
              <input
                id="username"
                type="text"
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
                placeholder={t('addMember.usernameOrEmail')}
                value={username || email}
                onChange={(e) => {
                  const value = e.target.value;
                  // Try to detect if it's an email
                  if (value.includes('@')) {
                    setEmail(value);
                    setUsername('');
                  } else {
                    setUsername(value);
                    setEmail('');
                  }
                }}
              />
              <p className="text-sm text-gray-500 mt-1">{t('addMember.provideUsernameOrEmail')}</p>
            </div>
            <div className="flex justify-end space-x-3">
              <button
                type="button"
                onClick={onClose}
                className="px-4 py-2 bg-gray-200 text-gray-700 rounded-md hover:bg-gray-300"
              >
                {t('addMember.cancel')}
              </button>
              <button
                type="submit"
                disabled={addMember.isPending}
                className="px-4 py-2 bg-indigo-600 text-white rounded-md hover:bg-indigo-700 disabled:opacity-50"
              >
                {addMember.isPending ? t('addMember.adding') : t('addMember.add')}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
};

