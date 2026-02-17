/**
 * Authentication hooks using TanStack Query.
 */
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { apiClient } from '../lib/apiClient';
import { saveToken, clearToken } from '../lib/apiClient';
import { User, UserCreate, UserUpdate } from '@client-lib/types';

export const useCurrentUser = () => {
  return useQuery<User>({
    queryKey: ['currentUser'],
    queryFn: () => apiClient.auth.getCurrentUser(),
    enabled: !!apiClient.getToken(),
  });
};

export const useLogin = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async ({ username, password }: { username: string; password: string }) => {
      const token = await apiClient.auth.login(username, password);
      saveToken(token.access_token);
      return apiClient.auth.getCurrentUser();
    },
    onSuccess: (user) => {
      queryClient.setQueryData(['currentUser'], user);
    },
  });
};

export const useRegister = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (data: UserCreate) => {
      await apiClient.auth.register(data);
      const token = await apiClient.auth.login(data.username, data.password);
      saveToken(token.access_token);
      return apiClient.auth.getCurrentUser();
    },
    onSuccess: (user) => {
      queryClient.setQueryData(['currentUser'], user);
    },
  });
};

export const useLogout = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async () => {
      clearToken();
    },
    onSuccess: () => {
      queryClient.clear();
    },
  });
};

export const useUpdateProfile = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (data: UserUpdate) => {
      return apiClient.auth.updateProfile(data);
    },
    onSuccess: (user) => {
      queryClient.setQueryData(['currentUser'], user);
    },
  });
};

