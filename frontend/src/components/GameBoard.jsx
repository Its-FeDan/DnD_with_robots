import { useState } from 'react';
import useGameStore from '../store/gameStore';
import ChatBox from './ChatBox';
import AgentStatus from './AgentStatus';
import InventoryPanel from './InventoryPanel';
import DynamicControls from './DynamicControls';

function useDragWidth(initial, invert = false) {
  const [width, setWidth] = useState(initial);

  const onMouseDown = (event) => {
    event.preventDefault();
    const startX = event.clientX;
    const startWidth = width;

    const onMove = (moveEvent) => {
      const delta = ((moveEvent.clientX - startX) / window.innerWidth) * 100;
      const next = invert ? startWidth - delta : startWidth + delta;
      setWidth(Math.min(48, Math.max(14, next)));
    };

    const onUp = () => {
      window.removeEventListener('mousemove', onMove);
      window.removeEventListener('mouseup', onUp);
    };

    window.addEventListener('mousemove', onMove);
    window.addEventListener('mouseup', onUp);
  };

  return [width, onMouseDown];
}

function ResizablePanel({ children, defaultHeight = 180, minHeight = 72 }) {
  const [height, setHeight] = useState(defaultHeight);

  const onMouseDown = (event) => {
    event.preventDefault();
    event.stopPropagation();
    const startY = event.clientY;
    const start = height;

    const onMove = (moveEvent) => {
      setHeight(Math.max(minHeight, start + (moveEvent.clientY - startY)));
    };

    const onUp = () => {
      window.removeEventListener('mousemove', onMove);
      window.removeEventListener('mouseup', onUp);
    };

    window.addEventListener('mousemove', onMove);
    window.addEventListener('mouseup', onUp);
  };

  return (
    <div className="resizable-panel" style={{ height }}>
      <div className="resizable-panel-body">{children}</div>
      <div className="splitter splitter-h panel-splitter" onMouseDown={onMouseDown} />
    </div>
  );
}

function GameBoard() {
  const gameState = useGameStore((state) => state.gameState);
  const [leftWidth, dragLeft] = useDragWidth(22);
  const [rightWidth, dragRight] = useDragWidth(22, true);
  const [headerHeight, setHeaderHeight] = useState(64);

  const dragHeader = (event) => {
    event.preventDefault();
    const startY = event.clientY;
    const start = headerHeight;
    const onMove = (moveEvent) => {
      setHeaderHeight(Math.min(160, Math.max(44, start + (moveEvent.clientY - startY))));
    };
    const onUp = () => {
      window.removeEventListener('mousemove', onMove);
      window.removeEventListener('mouseup', onUp);
    };
    window.addEventListener('mousemove', onMove);
    window.addEventListener('mouseup', onUp);
  };

  if (!gameState) {
    return <div className="loading">Loading game...</div>;
  }

  return (
    <div className="game-board">
      <div className="game-header" style={{ height: headerHeight, minHeight: headerHeight }}>
        <h1>{gameState.story.current_scene || 'Adventure'}</h1>
        <div className="game-info">
          <span>Turn: {gameState.turn_count}</span>
        </div>
      </div>
      <div className="splitter splitter-h" onMouseDown={dragHeader} />

      <div className="game-main">
        <div className="game-left" style={{ width: `${leftWidth}%`, flex: `0 0 ${leftWidth}%` }}>
          <AgentStatus />

          <ResizablePanel defaultHeight={200}>
            <div className="board-state">
              <h3>Scene Description</h3>
              <p>{gameState.story.narrative_arc || 'The adventure begins...'}</p>
            </div>
          </ResizablePanel>

          {gameState.story.quest_objectives && gameState.story.quest_objectives.length > 0 && (
            <ResizablePanel defaultHeight={160}>
              <div className="quest-objectives">
                <h3>Quest Objectives</h3>
                <ul>
                  {gameState.story.quest_objectives.map((obj, idx) => (
                    <li key={idx}>{obj}</li>
                  ))}
                </ul>
              </div>
            </ResizablePanel>
          )}

          <ResizablePanel defaultHeight={220}>
            <DynamicControls />
          </ResizablePanel>
        </div>

        <div className="splitter splitter-v" onMouseDown={dragLeft} />

        <div className="game-center">
          <ChatBox />
        </div>

        <div className="splitter splitter-v" onMouseDown={dragRight} />

        <div className="game-right" style={{ width: `${rightWidth}%`, flex: `0 0 ${rightWidth}%` }}>
          <ResizablePanel defaultHeight={320} minHeight={120}>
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
          </ResizablePanel>

          <ResizablePanel defaultHeight={240} minHeight={100}>
            <InventoryPanel characterId="player" />
          </ResizablePanel>
        </div>
      </div>
    </div>
  );
}

export default GameBoard;
