import create from 'zustand';
import { authAPI, usersAPI, messagesAPI } from '../services/api';

// Auth Store
export const useAuthStore = create((set) => ({
  user: null,
  token: null,
  isLoading: false,
  error: null,

  // Initialize from localStorage
  initialize: () => {
    const token = localStorage.getItem('access_token');
    const user = JSON.parse(localStorage.getItem('user') || 'null');
    if (token && user) {
      set({ token, user });
    }
  },

  // Register
  register: async (userData) => {
    set({ isLoading: true, error: null });
    try {
      const response = await authAPI.register(userData);
      const { access_token, user } = response.data;

      localStorage.setItem('access_token', access_token);
      localStorage.setItem('user', JSON.stringify(user));

      set({ user, token: access_token, isLoading: false });
      return { success: true };
    } catch (error) {
      const message = error.response?.data?.detail || 'Registration failed';
      set({ error: message, isLoading: false });
      return { success: false, error: message };
    }
  },

  // Login
  login: async (credentials) => {
    set({ isLoading: true, error: null });
    try {
      const response = await authAPI.login(credentials);
      const { access_token, user } = response.data;

      localStorage.setItem('access_token', access_token);
      localStorage.setItem('user', JSON.stringify(user));

      set({ user, token: access_token, isLoading: false });
      return { success: true };
    } catch (error) {
      const message = error.response?.data?.detail || 'Login failed';
      set({ error: message, isLoading: false });
      return { success: false, error: message };
    }
  },

  // Logout
  logout: () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('user');
    set({ user: null, token: null });
  },

  // Clear error
  clearError: () => set({ error: null }),
}));

// Chat Store
export const useChatStore = create((set, get) => ({
  conversations: {},
  contacts: [],
  selectedContact: null,
  messages: [],
  isLoading: false,

  // Set selected contact
  setSelectedContact: (contactId) => {
    set({ selectedContact: contactId });
    const state = get();
    if (state.conversations[contactId]) {
      set({ messages: state.conversations[contactId] });
    }
  },

  // Load contacts
  loadContacts: async () => {
    set({ isLoading: true });
    try {
      const response = await usersAPI.getContacts();
      set({ contacts: response.data, isLoading: false });
      return response.data;
    } catch (error) {
      console.error('Failed to load contacts:', error);
      set({ isLoading: false });
      return [];
    }
  },

  // Load conversation
  loadConversation: async (otherUserId) => {
    set({ isLoading: true });
    try {
      const response = await messagesAPI.getConversation(otherUserId, 50, 0);
      const messages = response.data;

      set((state) => ({
        conversations: {
          ...state.conversations,
          [otherUserId]: messages,
        },
        messages,
        isLoading: false,
      }));

      return messages;
    } catch (error) {
      console.error('Failed to load conversation:', error);
      set({ isLoading: false });
      return [];
    }
  },

  // Add message to conversation
  addMessage: (contactId, message) => {
    set((state) => ({
      conversations: {
        ...state.conversations,
        [contactId]: [...(state.conversations[contactId] || []), message],
      },
      messages:
        state.selectedContact === contactId
          ? [...state.messages, message]
          : state.messages,
    }));
  },

  // Add contact
  addContact: async (contactId) => {
    try {
      await usersAPI.addContact(contactId);
      // Reload contacts
      const response = await usersAPI.getContacts();
      set({ contacts: response.data });
      return { success: true };
    } catch (error) {
      console.error('Failed to add contact:', error);
      return { success: false };
    }
  },

  // Search users
  searchUsers: async (query) => {
    try {
      const response = await usersAPI.searchUsers(query);
      return response.data;
    } catch (error) {
      console.error('Failed to search users:', error);
      return [];
    }
  },
}));

export default { useAuthStore, useChatStore };
