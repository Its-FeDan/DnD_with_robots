import { create } from 'zustand';

const useGameStore = create((set, get) => ({
  // Game state
  gameId: null,
  gameState: null,
  setupComplete: false,

  // UI state
  agentStatuses: {},
  streamingMessages: {},

  // WebSocket
  ws: null,
  connected: false,

  // Actions
  setGameId: (gameId) => set({ gameId }),

  setGameState: (gameState) => set({ gameState }),

  setSetupComplete: (complete) => set({ setupComplete: complete }),

  updateAgentStatus: (agent, status) =>
    set((state) => ({
      agentStatuses: { ...state.agentStatuses, [agent]: status },
    })),

  addStreamingContent: (messageId, content) =>
    set((state) => ({
      streamingMessages: {
        ...state.streamingMessages,
        [messageId]: (state.streamingMessages[messageId] || '') + content,
      },
    })),

  clearStreamingMessage: (messageId) =>
    set((state) => {
      const newStreaming = { ...state.streamingMessages };
      delete newStreaming[messageId];
      return { streamingMessages: newStreaming };
    }),

  setWebSocket: (ws) => set({ ws, connected: true }),

  disconnectWebSocket: () => {
    const { ws } = get();
    if (ws) {
      ws.close();
    }
    set({ ws: null, connected: false });
  },
}));

export default useGameStore;
