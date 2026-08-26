import json
import uuid
from typing import Optional, Dict
from datetime import datetime
from pathlib import Path

from models.game_state import GameState, GameConfig
from config import config


class GameManager:
    def __init__(self):
        self.games: Dict[str, GameState] = {}
        self._ensure_storage_dirs()

    def _ensure_storage_dirs(self):
        """Ensure storage directories exist"""
        Path(config.SAVES_DIR).mkdir(parents=True, exist_ok=True)
        Path(config.ASSETS_DIR).mkdir(parents=True, exist_ok=True)
        Path(config.MEMORIES_DIR).mkdir(parents=True, exist_ok=True)

    def create_game(self, game_config: GameConfig) -> GameState:
        """Create a new game instance"""
        from models.character import Character, CharacterType, Attribute, AttributeType

        game_id = f"game_{uuid.uuid4().hex[:12]}"
        game_state = GameState(
            game_id=game_id,
            config=game_config
        )

        # Create player character
        player = Character(
            id="player",
            name="Player",  # Will be set by GC based on story
            type=CharacterType.PLAYER,
            attributes={
                "health": Attribute(current=100, max=100, type=AttributeType.STANDARD),
                "money": Attribute(current=50, type=AttributeType.STANDARD)
            },
            inventory=[],
            system_prompt=f"You are the player character. Background: {game_config.player_background or 'An adventurer seeking glory.'}"
        )
        game_state.characters["player"] = player

        self.games[game_id] = game_state
        return game_state

    def get_game(self, game_id: str) -> Optional[GameState]:
        """Get game by ID, loading from disk if needed"""
        game = self.games.get(game_id)
        if game:
            return game
        return self.load_game(game_id)

    def save_game(self, game_id: str) -> bool:
        """Save game state to disk"""
        game = self.get_game(game_id)
        if not game:
            return False

        game.last_saved = datetime.utcnow().isoformat() + "Z"

        save_path = Path(config.SAVES_DIR) / f"{game_id}.json"

        # Convert to dict and save
        game_dict = game.model_dump()

        with open(save_path, 'w') as f:
            json.dump(game_dict, f, indent=2)

        return True

    def load_game(self, game_id: str) -> Optional[GameState]:
        """Load game state from disk"""
        save_path = Path(config.SAVES_DIR) / f"{game_id}.json"

        if not save_path.exists():
            return None

        with open(save_path, 'r') as f:
            game_dict = json.load(f)

        game_state = GameState(**game_dict)
        self.games[game_id] = game_state
        return game_state

    def list_saves(self):
        """List all saved games with metadata"""
        saves_dir = Path(config.SAVES_DIR)
        saves = []

        for save_file in saves_dir.glob("*.json"):
            try:
                with open(save_file, 'r') as f:
                    game_dict = json.load(f)

                # Extract relevant metadata
                saves.append({
                    "game_id": game_dict.get("game_id"),
                    "config": game_dict.get("config"),
                    "turn_count": game_dict.get("turn_count", 0),
                    "last_saved": game_dict.get("last_saved"),
                    "created_at": game_dict.get("created_at")
                })
            except Exception as e:
                print(f"Error reading save file {save_file}: {e}")
                continue

        # Sort by last_saved, most recent first
        saves.sort(key=lambda x: x.get("last_saved", ""), reverse=True)
        return saves

    def get_board_state_summary(self, game_id: str) -> str:
        """Generate a board state summary for DM context"""
        game = self.get_game(game_id)
        if not game:
            return "No game state available"

        summary_parts = [
            f"Current Scene: {game.story.current_scene}",
            f"Turn: {game.turn_count}",
            f"Last Update: {game.dm_state.last_board_update}",
            "",
            "Characters:"
        ]

        for char_id, char in game.characters.items():
            attrs = []
            for attr_name, attr in char.attributes.items():
                if attr.max:
                    attrs.append(f"{attr_name}: {attr.current}/{attr.max}")
                else:
                    attrs.append(f"{attr_name}: {attr.current}")

            position = f"({char.position.x}, {char.position.y})" if char.position else "no position"
            summary_parts.append(f"  - {char.name} ({char.type.value}): {', '.join(attrs)}, Position: {position}")

            if char.active_effects:
                effects = [f"{e.name} ({e.duration_turns} turns)" for e in char.active_effects]
                summary_parts.append(f"    Effects: {', '.join(effects)}")

        if game.assets:
            summary_parts.append("")
            summary_parts.append("Assets on map:")
            for asset in game.assets:
                pos = f"({asset.position['x']}, {asset.position['y']})"
                summary_parts.append(f"  - {asset.name} ({asset.type}) at {pos}")

        return "\n".join(summary_parts)

    def increment_turn(self, game_id: str):
        """Increment turn counter and handle auto-save"""
        game = self.get_game(game_id)
        if not game:
            return

        game.turn_count += 1

        # Auto-save every N turns
        if game.turn_count % config.AUTO_SAVE_INTERVAL == 0:
            self.save_game(game_id)

    def trim_message_history(self, game_id: str):
        """Trim message history to last N turns"""
        game = self.get_game(game_id)
        if not game:
            return

        if len(game.message_history) > config.MAX_TURNS_HISTORY:
            game.message_history = game.message_history[-config.MAX_TURNS_HISTORY:]


# Global game manager instance
game_manager = GameManager()
