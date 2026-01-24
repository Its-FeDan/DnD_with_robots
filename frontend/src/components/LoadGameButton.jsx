import { useState } from 'react';

function LoadGameButton({ onLoadGame }) {
  const [isLoading, setIsLoading] = useState(false);
  const [savedGames, setSavedGames] = useState([]);
  const [showModal, setShowModal] = useState(false);
  const [error, setError] = useState(null);

  const fetchSavedGames = async () => {
    setIsLoading(true);
    setError(null);

    try {
      const response = await fetch('http://localhost:8000/api/games/saves');

      if (!response.ok) {
        throw new Error('Failed to fetch saved games');
      }

      const data = await response.json();
      setSavedGames(data.saves || []);
      setShowModal(true);
    } catch (err) {
      setError(err.message);
      console.error('Error fetching saved games:', err);
    } finally {
      setIsLoading(false);
    }
  };

  const handleLoadGame = async (gameId) => {
    setIsLoading(true);
    setError(null);

    try {
      const response = await fetch(`http://localhost:8000/api/games/${gameId}/load`, {
        method: 'POST',
      });

      if (!response.ok) {
        throw new Error('Failed to load game');
      }

      const data = await response.json();

      // Close modal and call parent callback
      setShowModal(false);
      if (onLoadGame) {
        onLoadGame(data.game_state);
      }
    } catch (err) {
      setError(err.message);
      console.error('Error loading game:', err);
    } finally {
      setIsLoading(false);
    }
  };

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleDateString() + ' ' + date.toLocaleTimeString();
  };

  return (
    <>
      <button
        type="button"
        onClick={fetchSavedGames}
        disabled={isLoading}
        className="load-game-button"
      >
        {isLoading ? 'Loading...' : 'Load Saved Game'}
      </button>

      {showModal && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h2>Load Saved Game</h2>
              <button className="close-button" onClick={() => setShowModal(false)}>
                ×
              </button>
            </div>

            {error && (
              <div className="error-message">
                {error}
              </div>
            )}

            <div className="saved-games-list">
              {savedGames.length === 0 ? (
                <p className="no-saves-message">No saved games found</p>
              ) : (
                savedGames.map((save) => (
                  <div key={save.game_id} className="saved-game-item">
                    <div className="save-info">
                      <h3>{save.config?.theme || 'Untitled Adventure'}</h3>
                      <p className="save-meta">
                        Turn {save.turn_count || 0} •
                        Saved: {formatDate(save.last_saved)}
                      </p>
                      {save.config?.player_background && (
                        <p className="save-background">{save.config.player_background}</p>
                      )}
                    </div>
                    <button
                      onClick={() => handleLoadGame(save.game_id)}
                      disabled={isLoading}
                      className="load-save-button"
                    >
                      Load
                    </button>
                  </div>
                ))
              )}
            </div>

            <div className="modal-footer">
              <button onClick={() => setShowModal(false)} className="cancel-button">
                Cancel
              </button>
            </div>
          </div>
        </div>
      )}

      <style jsx>{`
        .load-game-button {
          margin-top: 1rem;
          padding: 0.75rem 1.5rem;
          background: #555;
          color: white;
          border: none;
          border-radius: 4px;
          cursor: pointer;
          font-size: 1rem;
        }

        .load-game-button:hover {
          background: #666;
        }

        .load-game-button:disabled {
          background: #444;
          cursor: not-allowed;
        }

        .modal-overlay {
          position: fixed;
          top: 0;
          left: 0;
          right: 0;
          bottom: 0;
          background: rgba(0, 0, 0, 0.7);
          display: flex;
          align-items: center;
          justify-content: center;
          z-index: 1000;
        }

        .modal-content {
          background: #1a1a1a;
          border-radius: 8px;
          padding: 2rem;
          max-width: 600px;
          width: 90%;
          max-height: 80vh;
          overflow-y: auto;
          box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
        }

        .modal-header {
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 1.5rem;
        }

        .modal-header h2 {
          margin: 0;
          color: #fff;
        }

        .close-button {
          background: none;
          border: none;
          color: #888;
          font-size: 2rem;
          cursor: pointer;
          padding: 0;
          width: 30px;
          height: 30px;
          line-height: 1;
        }

        .close-button:hover {
          color: #fff;
        }

        .error-message {
          background: #ff4444;
          color: white;
          padding: 0.75rem;
          border-radius: 4px;
          margin-bottom: 1rem;
        }

        .saved-games-list {
          display: flex;
          flex-direction: column;
          gap: 1rem;
          margin-bottom: 1.5rem;
        }

        .no-saves-message {
          text-align: center;
          color: #888;
          padding: 2rem;
        }

        .saved-game-item {
          display: flex;
          justify-content: space-between;
          align-items: center;
          padding: 1rem;
          background: #2a2a2a;
          border-radius: 4px;
          border: 1px solid #333;
        }

        .saved-game-item:hover {
          border-color: #555;
        }

        .save-info {
          flex: 1;
        }

        .save-info h3 {
          margin: 0 0 0.5rem 0;
          color: #fff;
          font-size: 1.1rem;
        }

        .save-meta {
          margin: 0;
          color: #888;
          font-size: 0.9rem;
        }

        .save-background {
          margin: 0.5rem 0 0 0;
          color: #aaa;
          font-size: 0.85rem;
          font-style: italic;
        }

        .load-save-button {
          padding: 0.5rem 1rem;
          background: #4a9eff;
          color: white;
          border: none;
          border-radius: 4px;
          cursor: pointer;
        }

        .load-save-button:hover {
          background: #3a8eef;
        }

        .load-save-button:disabled {
          background: #555;
          cursor: not-allowed;
        }

        .modal-footer {
          display: flex;
          justify-content: flex-end;
          gap: 0.5rem;
        }

        .cancel-button {
          padding: 0.5rem 1rem;
          background: #555;
          color: white;
          border: none;
          border-radius: 4px;
          cursor: pointer;
        }

        .cancel-button:hover {
          background: #666;
        }
      `}</style>
    </>
  );
}

export default LoadGameButton;
