/**
 * Groups API methods.
 */
import { ExpenseSettlementClient } from '../client';
import { Group, GroupCreate, GroupMemberAdd } from '../types';

export class GroupsAPI {
  constructor(private client: ExpenseSettlementClient) {}

  /**
   * Get all groups where current user is a member.
   */
  async getGroups(): Promise<Group[]> {
    return this.client.request<Group[]>('GET', '/api/groups/');
  }

  /**
   * Create a new group.
   */
  async createGroup(data: GroupCreate): Promise<Group> {
    return this.client.request<Group>('POST', '/api/groups/', data);
  }

  /**
   * Get group details.
   */
  async getGroup(id: number): Promise<Group> {
    return this.client.request<Group>('GET', `/api/groups/${id}`);
  }

  /**
   * Update a group.
   */
  async updateGroup(id: number, data: GroupCreate): Promise<Group> {
    return this.client.request<Group>('PUT', `/api/groups/${id}`, data);
  }

  /**
   * Delete a group.
   */
  async deleteGroup(id: number): Promise<void> {
    return this.client.request<void>('DELETE', `/api/groups/${id}`);
  }

  /**
   * Add a member to a group.
   */
  async addMember(groupId: number, data: GroupMemberAdd): Promise<Group> {
    return this.client.request<Group>(
      'POST',
      `/api/groups/${groupId}/members`,
      data,
    );
  }

  /**
   * Remove a member from a group.
   */
  async removeMember(groupId: number, userId: number): Promise<void> {
    return this.client.request<void>(
      'DELETE',
      `/api/groups/${groupId}/members/${userId}`,
    );
  }
}

