import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '../../test/utils';
import { CreateGroupModal } from '../../components/CreateGroupModal';

// Mock the useGroups hook
vi.mock('../../hooks/useGroups', () => ({
  useCreateGroup: () => ({
    mutateAsync: vi.fn(),
    isPending: false,
  }),
}));

describe('CreateGroupModal', () => {
  it('renders modal with form fields', () => {
    const onClose = vi.fn();
    const onSuccess = vi.fn();

    render(<CreateGroupModal onClose={onClose} onSuccess={onSuccess} />);

    // Check if modal title is rendered (using English translation)
    expect(screen.getByText('Create Group')).toBeInTheDocument();

    // Check if form fields are rendered (using English translations)
    expect(screen.getByLabelText(/Group Name/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/Description/i)).toBeInTheDocument();
  });

  it('has cancel and create buttons', () => {
    const onClose = vi.fn();
    const onSuccess = vi.fn();

    render(<CreateGroupModal onClose={onClose} onSuccess={onSuccess} />);

    // Use exact text from translations
    expect(screen.getByRole('button', { name: 'Cancel' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Create' })).toBeInTheDocument();
  });
});

