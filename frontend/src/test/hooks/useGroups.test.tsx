/**
 * Tests for useGroups hooks.
 */
import { ReactNode } from 'react';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import { renderHook, waitFor } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import {
  useGroups,
  useGroup,
  useCreateGroup,
  useUpdateGroup,
  useAddMember,
  useRemoveMember,
} from '../../hooks/useGroups';
import { apiClient } from '../../lib/apiClient';

// Mock the API client
vi.mock('../../lib/apiClient', () => ({
  apiClient: {
    groups: {
      getGroups: vi.fn(),
      getGroup: vi.fn(),
      createGroup: vi.fn(),
      updateGroup: vi.fn(),
      addMember: vi.fn(),
      removeMember: vi.fn(),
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

describe('useGroups', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('fetches groups successfully', async () => {
    const mockGroups = [
      {
        id: 1,
        name: 'Test Group',
        description: 'Test Description',
        created_by: 1,
        created_at: '2024-01-15T00:00:00Z',
        updated_at: '2024-01-15T00:00:00Z',
        members: [],
      },
    ];

    vi.mocked(apiClient.groups.getGroups).mockResolvedValue(mockGroups);

    const { result } = renderHook(() => useGroups(), {
      wrapper: createWrapper(),
    });

    await waitFor(() => {
      expect(result.current.isSuccess).toBe(true);
    });

    expect(result.current.data).toEqual(mockGroups);
    expect(apiClient.groups.getGroups).toHaveBeenCalled();
  });

  it('handles error when fetching groups fails', async () => {
    vi.mocked(apiClient.groups.getGroups).mockRejectedValue(new Error('Failed to fetch'));

    const { result } = renderHook(() => useGroups(), {
      wrapper: createWrapper(),
    });

    await waitFor(() => {
      expect(result.current.isError).toBe(true);
    });

    expect(result.current.error).toBeTruthy();
  });
});

describe('useGroup', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('fetches single group successfully', async () => {
    const mockGroup = {
      id: 1,
      name: 'Test Group',
      description: 'Test Description',
      created_by: 1,
      created_at: '2024-01-15T00:00:00Z',
      updated_at: '2024-01-15T00:00:00Z',
      members: [],
    };

    vi.mocked(apiClient.groups.getGroup).mockResolvedValue(mockGroup);

    const { result } = renderHook(() => useGroup(1), {
      wrapper: createWrapper(),
    });

    await waitFor(() => {
      expect(result.current.isSuccess).toBe(true);
    });

    expect(result.current.data).toEqual(mockGroup);
    expect(apiClient.groups.getGroup).toHaveBeenCalledWith(1);
  });

  it('does not fetch when groupId is undefined', () => {
    const { result } = renderHook(() => useGroup(undefined), {
      wrapper: createWrapper(),
    });

    expect(result.current.isFetching).toBe(false);
    expect(apiClient.groups.getGroup).not.toHaveBeenCalled();
  });
});

describe('useCreateGroup', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('creates group successfully', async () => {
    const mockGroup = {
      id: 1,
      name: 'New Group',
      description: 'New Description',
      created_by: 1,
      created_at: '2024-01-15T00:00:00Z',
      updated_at: '2024-01-15T00:00:00Z',
      members: [],
    };

    vi.mocked(apiClient.groups.createGroup).mockResolvedValue(mockGroup);

    const { result } = renderHook(() => useCreateGroup(), {
      wrapper: createWrapper(),
    });

    const groupData = {
      name: 'New Group',
      description: 'New Description',
    };

    result.current.mutate(groupData);

    await waitFor(() => {
      expect(result.current.isSuccess).toBe(true);
    });

    expect(apiClient.groups.createGroup).toHaveBeenCalledWith(groupData);
  });
});

describe('useUpdateGroup', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('updates group successfully', async () => {
    const mockGroup = {
      id: 1,
      name: 'Updated Group',
      description: 'Updated Description',
      created_by: 1,
      created_at: '2024-01-15T00:00:00Z',
      updated_at: '2024-01-15T00:00:00Z',
      members: [],
    };

    vi.mocked(apiClient.groups.updateGroup).mockResolvedValue(mockGroup);

    const { result } = renderHook(() => useUpdateGroup(), {
      wrapper: createWrapper(),
    });

    const groupData = {
      name: 'Updated Group',
      description: 'Updated Description',
    };

    result.current.mutate({ id: 1, data: groupData });

    await waitFor(() => {
      expect(result.current.isSuccess).toBe(true);
    });

    expect(apiClient.groups.updateGroup).toHaveBeenCalledWith(1, groupData);
  });
});

describe('useAddMember', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('adds member successfully', async () => {
    const mockGroup = {
      id: 1,
      name: 'Test Group',
      description: 'Test Description',
      created_by: 1,
      created_at: '2024-01-15T00:00:00Z',
      updated_at: '2024-01-15T00:00:00Z',
      members: [
        {
          id: 1,
          group_id: 1,
          user_id: 2,
          role: 'member',
          joined_at: '2024-01-15T00:00:00Z',
          user: {
            id: 2,
            username: 'newuser',
            email: 'newuser@example.com',
            full_name: null,
            created_at: '2024-01-15T00:00:00Z',
            updated_at: '2024-01-15T00:00:00Z',
          },
        },
      ],
    };

    vi.mocked(apiClient.groups.addMember).mockResolvedValue(mockGroup);

    const { result } = renderHook(() => useAddMember(), {
      wrapper: createWrapper(),
    });

    const memberData = {
      username: 'newuser',
    };

    result.current.mutate({ groupId: 1, data: memberData });

    await waitFor(() => {
      expect(result.current.isSuccess).toBe(true);
    });

    expect(apiClient.groups.addMember).toHaveBeenCalledWith(1, memberData);
  });
});

describe('useRemoveMember', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('removes member successfully', async () => {
    vi.mocked(apiClient.groups.removeMember).mockResolvedValue(undefined);

    const { result } = renderHook(() => useRemoveMember(), {
      wrapper: createWrapper(),
    });

    result.current.mutate({ groupId: 1, userId: 2 });

    await waitFor(() => {
      expect(result.current.isSuccess).toBe(true);
    });

    expect(apiClient.groups.removeMember).toHaveBeenCalledWith(1, 2);
  });
});

