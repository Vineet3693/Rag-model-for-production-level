import { create } from 'zustand';
import axios from 'axios';
import { getIdToken } from '../firebase/auth';
import { saveQuery } from '../firebase/firestore';
import { logQueryEvent } from '../firebase/analytics';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export const useChatStore = create((set, get) => ({
  messages: [],
  isLoading: false,
  error: null,
  currentQueryId: null,

  addMessage: (message) => set((state) => ({
    messages: [...state.messages, message]
  })),

  clearMessages: () => set({ messages: [], currentQueryId: null, error: null }),

  sendMessage: async (queryText, userId) => {
    const { addMessage } = get();
    
    // Add user message
    addMessage({ role: 'user', content: queryText });
    set({ isLoading: true, error: null });

    const startTime = Date.now();
    
    try {
      const token = await getIdToken();
      const response = await axios.post(
        `${API_BASE_URL}/api/v1/query`,
        { query: queryText },
        { headers: { Authorization: `Bearer ${token}` } }
      );

      const { answer, sources, query_id } = response.data;
      const responseTime = Date.now() - startTime;

      // Save to Firestore
      await saveQuery(userId, {
        query: queryText,
        answer,
        sources,
        responseTime
      });

      // Log analytics
      logQueryEvent(query_id, queryText, responseTime);

      // Add assistant message
      addMessage({ 
        role: 'assistant', 
        content: answer,
        sources,
        queryId: query_id
      });

      set({ isLoading: false, currentQueryId: query_id });
    } catch (error) {
      console.error('Chat error:', error);
      addMessage({ 
        role: 'assistant', 
        content: 'Sorry, I encountered an error. Please try again.' 
      });
      set({ 
        isLoading: false, 
        error: error.message 
      });
    }
  }
}));

export default useChatStore;
