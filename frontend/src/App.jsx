import { useState, useEffect } from 'react';
import SetupForm from './components/SetupForm';
import GameBoard from './components/GameBoard';
import useGameStore from './store/gameStore';
import websocket from './services/websocket';
import './styles/main.css';

function App() {
  const [loading, setLoading] = useState(false);

  const gameId = useGameStore((state) => state.gameId);
  const setGameId = useGameStore((state) => state.setGameId);
  const setGameState = useGameStore((state) => state.setGameState);
  const setupComplete = useGameStore((state) => state.setupComplete);
  const setSetupComplete = useGameStore((state) => state.setSetupComplete);
  const updateAgentStatus = useGameStore((state) => state.updateAgentStatus);
  const addStreamingContent = useGameStore((state) => state.addStreamingContent);
  const agentStatuses = useGameStore((state) => state.agentStatuses);

  useEffect(() => {
    if (gameId) {
      // Connect WebSocket
      const clientId = `client_${Math.random().toString(36).substring(7)}`;
      const ws = websocket.connect(gameId, clientId);

      websocket.onMessage((data) => {
        switch (data.type) {
          case 'game_state':
          case 'game_state_update':
            setGameState(data.data);
            if (data.data.gc_setup_complete) {
              setSetupComplete(true);
            }
            break;

          case 'agent_status':
            updateAgentStatus(data.agent, data.status);
            break;

          case 'message_stream':
            addStreamingContent(data.message_id, data.content);
            break;

          case 'message_complete':
            useGameStore.getState().clearStreamingMessage(data.message_id);
            break;

          case 'error':
            console.error('Server error:', data.message);
            break;
        }
      });

      return () => {
        websocket.disconnect();
      };
    }
  }, [gameId]);

  const handleSetupSubmit = async (formData) => {
    setLoading(true);

    try {
      const response = await fetch('/api/games', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(formData),
      });

      const data = await response.json();
      setGameId(data.game_id);

      // TODO: Trigger Game Constructor agent in Phase 2
    } catch (error) {
      console.error('Failed to create game:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleLoadGame = (gameState) => {
    // Set game ID and state from loaded game
    setGameId(gameState.game_id);
    setGameState(gameState);
    if (gameState.gc_setup_complete) {
      setSetupComplete(true);
    }
  };

  if (loading) {
    return (
      <div className="loading-screen">
        <h2>Creating your adventure...</h2>
        <div className="spinner"></div>
      </div>
    );
  }

  if (!gameId) {
    return <SetupForm onSubmit={handleSetupSubmit} onLoadGame={handleLoadGame} />;
  }

  if (!setupComplete) {
    const gcStatus = agentStatuses['Game Constructor'];
    return (
      <div className="loading-screen">
        <h2>Game Constructor is preparing your adventure...</h2>
        <div className="spinner"></div>
        {gcStatus && (
          <p className="agent-status">{gcStatus}</p>
        )}
      </div>
    );
  }

  return <GameBoard />;
}

export default App;
