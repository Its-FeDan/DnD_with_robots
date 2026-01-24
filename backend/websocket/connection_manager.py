from fastapi import WebSocket
from typing import Dict, List
import json


class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket, client_id: str):
        await websocket.accept()
        self.active_connections[client_id] = websocket

    def disconnect(self, client_id: str):
        if client_id in self.active_connections:
            del self.active_connections[client_id]

    async def send_message(self, client_id: str, message: dict):
        """Send message to specific client"""
        if client_id in self.active_connections:
            await self.active_connections[client_id].send_json(message)

    async def broadcast(self, message: dict):
        """Send message to all connected clients"""
        for connection in self.active_connections.values():
            await connection.send_json(message)

    async def send_agent_status(self, agent_name: str, status: str):
        """Send agent status update to all clients"""
        await self.broadcast({
            "type": "agent_status",
            "agent": agent_name,
            "status": status
        })

    async def send_game_state_update(self, game_state: dict):
        """Send game state update to all clients"""
        await self.broadcast({
            "type": "game_state_update",
            "data": game_state
        })

    async def stream_message(self, message_id: str, content_chunk: str):
        """Stream message content chunk by chunk"""
        await self.broadcast({
            "type": "message_stream",
            "message_id": message_id,
            "content": content_chunk
        })

    async def send_error(self, client_id: str, error: str):
        """Send error message to specific client"""
        await self.send_message(client_id, {
            "type": "error",
            "message": error
        })


# Global connection manager instance
connection_manager = ConnectionManager()
