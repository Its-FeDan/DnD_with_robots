from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional
import uuid
import asyncio

from models.game_state import GameConfig
from models.message import Message, MessageSender, MessageRecipient, MessageVisibility
from services.game_manager import game_manager
from websocket.connection_manager import connection_manager
from agents.game_constructor import run_game_constructor
from agents.dm import run_dm_turn
from agents.npc import process_npc_message
import random

app = FastAPI(title="AI RPG Backend")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class CreateGameRequest(BaseModel):
    adventure_length_minutes: int = 20
    party_size: Optional[int] = None
    theme: Optional[str] = None
    player_background: Optional[str] = None


@app.get("/")
async def root():
    return {"message": "AI RPG Backend", "status": "running"}


@app.post("/api/games")
async def create_game(request: CreateGameRequest, background_tasks: BackgroundTasks):
    """Create a new game"""
    game_config = GameConfig(**request.model_dump())
    game_state = game_manager.create_game(game_config)

    # Start Game Constructor in background
    background_tasks.add_task(run_game_constructor, game_state.game_id)

    return {
        "game_id": game_state.game_id,
        "created_at": game_state.created_at
    }


@app.get("/api/games/saves")
async def list_saved_games():
    """List all saved games - MUST be before {game_id} route"""
    saves = game_manager.list_saves()
    return {"saves": saves}


@app.get("/api/games/{game_id}")
async def get_game(game_id: str):
    """Get game state"""
    game = game_manager.get_game(game_id)
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")

    return game.model_dump()


@app.post("/api/games/{game_id}/save")
async def save_game(game_id: str):
    """Save game state"""
    success = game_manager.save_game(game_id)
    if not success:
        raise HTTPException(status_code=404, detail="Game not found")

    return {"status": "saved"}


@app.post("/api/games/{game_id}/load")
async def load_game(game_id: str):
    """Load game state and make it active"""
    game = game_manager.load_game(game_id)
    if not game:
        raise HTTPException(status_code=404, detail="Game save not found")

    return {"game_state": game.model_dump(), "game_id": game_id}


@app.websocket("/ws/{game_id}/{client_id}")
async def websocket_endpoint(websocket: WebSocket, game_id: str, client_id: str):
    """WebSocket endpoint for real-time game communication"""
    await connection_manager.connect(websocket, client_id)

    try:
        # Send initial game state
        game = game_manager.get_game(game_id)
        if game:
            await connection_manager.send_message(client_id, {
                "type": "game_state",
                "data": game.model_dump()
            })

        # Listen for messages
        while True:
            data = await websocket.receive_json()

            # Handle different message types
            message_type = data.get("type")

            if message_type == "player_message":
                # Handle player messages (will be processed by agents)
                await handle_player_message(game_id, client_id, data)

            elif message_type == "end_turn":
                # Handle end turn
                await handle_end_turn(game_id, client_id)

            elif message_type == "ping":
                # Keep-alive ping
                await connection_manager.send_message(client_id, {"type": "pong"})

    except WebSocketDisconnect:
        connection_manager.disconnect(client_id)
    except Exception as e:
        print(f"WebSocket error: {e}")
        connection_manager.disconnect(client_id)


async def handle_player_message(game_id: str, client_id: str, data: dict):
    """Handle player message and route to appropriate agents"""
    game = game_manager.get_game(game_id)
    if not game:
        return

    # Create player message
    message = Message(
        id=f"msg_{uuid.uuid4().hex[:8]}",
        sender=MessageSender(id="player", name="Player", type="player"),
        recipients=[MessageRecipient(id=r, type="character") for r in data.get("recipients", ["dm"])],
        content=data.get("content", ""),
        attachments=data.get("attachments", []),
        visibility=MessageVisibility(data.get("visibility", "public"))
    )

    # Add to message history
    game.message_history.append(message)
    game_manager.trim_message_history(game_id)

    # Broadcast message to all clients
    await connection_manager.send_game_state_update(game.model_dump())

    await connection_manager.send_message(client_id, {
        "type": "message_received",
        "message_id": message.id
    })

    # Trigger NPC/Companion responses if they're mentioned
    npc_recipients = [r.id for r in message.recipients if r.id != "dm"]

    if npc_recipients:
        # Randomize response order
        random.shuffle(npc_recipients)

        for npc_id in npc_recipients:
            if npc_id in game.characters:
                char = game.characters[npc_id]
                if char.type.value in ["companion", "npc"]:
                    await process_npc_message(game_id, npc_id, message.content)


async def handle_end_turn(game_id: str, client_id: str):
    """Handle player ending their turn"""
    game_manager.increment_turn(game_id)
    game = game_manager.get_game(game_id)

    if game and game.game_started:
        # Trigger DM turn
        await run_dm_turn(game_id)
    elif game:
        await connection_manager.send_game_state_update(game.model_dump())


from config import config
from pathlib import Path

Path(config.ASSETS_DIR).mkdir(parents=True, exist_ok=True)
app.mount("/assets", StaticFiles(directory=config.ASSETS_DIR), name="assets")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
