class WebSocketService {
  constructor() {
    this.ws = null;
    this.gameId = null;
    this.clientId = null;
    this.messageHandlers = [];
    this.reconnectAttempts = 0;
    this.maxReconnectAttempts = 5;
  }

  connect(gameId, clientId) {
    this.gameId = gameId;
    this.clientId = clientId;

    const wsUrl = `ws://localhost:8000/ws/${gameId}/${clientId}`;
    this.ws = new WebSocket(wsUrl);

    this.ws.onopen = () => {
      console.log('WebSocket connected');
      this.reconnectAttempts = 0;
    };

    this.ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        this.handleMessage(data);
      } catch (error) {
        console.error('Failed to parse WebSocket message:', error);
      }
    };

    this.ws.onerror = (error) => {
      console.error('WebSocket error:', error);
    };

    this.ws.onclose = () => {
      console.log('WebSocket disconnected');
      this.attemptReconnect();
    };

    return this.ws;
  }

  attemptReconnect() {
    if (this.reconnectAttempts < this.maxReconnectAttempts) {
      this.reconnectAttempts++;
      setTimeout(() => {
        console.log(`Reconnecting... Attempt ${this.reconnectAttempts}`);
        this.connect(this.gameId, this.clientId);
      }, 2000 * this.reconnectAttempts);
    }
  }

  handleMessage(data) {
    this.messageHandlers.forEach((handler) => handler(data));
  }

  onMessage(handler) {
    this.messageHandlers.push(handler);
  }

  send(data) {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify(data));
    } else {
      console.error('WebSocket not connected');
    }
  }

  sendPlayerMessage(content, recipients, attachments = []) {
    this.send({
      type: 'player_message',
      content,
      recipients,
      attachments,
    });
  }

  endTurn() {
    this.send({
      type: 'end_turn',
    });
  }

  disconnect() {
    if (this.ws) {
      this.ws.close();
      this.ws = null;
    }
  }
}

export default new WebSocketService();
