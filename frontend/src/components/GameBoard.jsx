import useGameStore from '../store/gameStore';
import ChatBox from './ChatBox';
import AgentStatus from './AgentStatus';
import InventoryPanel from './InventoryPanel';
import DynamicControls from './DynamicControls';

function GameBoard() {
  const gameState = useGameStore((state) => state.gameState);

  if (!gameState) {
    return <div className="loading">Loading game...</div>;
  }

  return (
    <div className="game-board">
      <div className="game-header">
        <h1>{gameState.story.current_scene || 'Adventure'}</h1>
        <div className="game-info">
          <span>Turn: {gameState.turn_count}</span>
        </div>
      </div>

      <div className="game-main">
        <div className="game-left">
          <AgentStatus />

          <div className="board-state">
            <h3>Scene Description</h3>
            <p>{gameState.story.narrative_arc || 'The adventure begins...'}</p>
          </div>

          {gameState.story.quest_objectives && gameState.story.quest_objectives.length > 0 && (
            <div className="quest-objectives">
              <h3>Quest Objectives</h3>
              <ul>
                {gameState.story.quest_objectives.map((obj, idx) => (
                  <li key={idx}>{obj}</li>
                ))}
              </ul>
            </div>
          )}

          <DynamicControls />
        </div>

        <div className="game-center">
          <ChatBox />
        </div>

        <div className="game-right">
          <div className="characters-panel">
            <h3>Characters</h3>
            {Object.values(gameState.characters || {}).map((char) => (
              <div key={char.id} className="character-card">
                {char.avatar_url && (
                  <img src={char.avatar_url} alt={char.name} className="character-avatar" />
                )}
                <h4>{char.name}</h4>
                <div className="character-type">{char.type}</div>
                {Object.entries(char.attributes || {}).map(([name, attr]) => (
                  <div key={name} className="attribute">
                    <span className="attr-name">{name}:</span>
                    <span className="attr-value">
                      {attr.current}
                      {attr.max && `/${attr.max}`}
                    </span>
                  </div>
                ))}
              </div>
            ))}
          </div>

          <InventoryPanel characterId="player" />
        </div>
      </div>
    </div>
  );
}

export default GameBoard;
