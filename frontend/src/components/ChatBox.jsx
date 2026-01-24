import { useState, useRef, useEffect } from 'react';
import useGameStore from '../store/gameStore';
import websocket from '../services/websocket';

function ChatBox() {
  const [message, setMessage] = useState('');
  const [selectedRecipients, setSelectedRecipients] = useState(['dm']);
  const messagesEndRef = useRef(null);

  const gameState = useGameStore((state) => state.gameState);
  const streamingMessages = useGameStore((state) => state.streamingMessages);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [gameState?.message_history, streamingMessages]);

  const handleSendMessage = (e) => {
    e.preventDefault();
    if (!message.trim()) return;

    websocket.sendPlayerMessage(message, selectedRecipients);
    setMessage('');
  };

  const handleEndTurn = () => {
    websocket.endTurn();
  };

  return (
    <div className="chatbox-container">
      <div className="messages-container">
        {gameState?.message_history?.map((msg) => (
          <div key={msg.id} className={`message message-${msg.sender.type}`}>
            <div className="message-header">
              <span className="message-sender">{msg.sender.name}</span>
              <span className="message-time">{new Date(msg.timestamp).toLocaleTimeString()}</span>
            </div>
            <div className="message-content">{msg.content}</div>
          </div>
        ))}

        {Object.entries(streamingMessages).map(([msgId, content]) => (
          <div key={msgId} className="message message-streaming">
            <div className="message-content">{content}</div>
          </div>
        ))}

        <div ref={messagesEndRef} />
      </div>

      <form onSubmit={handleSendMessage} className="message-input-form">
        <div className="recipient-selector">
          <label>To:</label>
          <select
            multiple
            value={selectedRecipients}
            onChange={(e) =>
              setSelectedRecipients(
                Array.from(e.target.selectedOptions, (option) => option.value)
              )
            }
          >
            <option value="dm">DM</option>
            {Object.values(gameState?.characters || {})
              .filter((char) => char.type === 'companion' || char.type === 'npc')
              .map((char) => (
                <option key={char.id} value={char.id}>
                  {char.name}
                </option>
              ))}
          </select>
        </div>

        <textarea
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          placeholder="Type your message..."
          rows="3"
        />

        <div className="chat-actions">
          <button type="submit">Send</button>
          <button type="button" onClick={handleEndTurn}>
            End Turn
          </button>
        </div>
      </form>
    </div>
  );
}

export default ChatBox;
