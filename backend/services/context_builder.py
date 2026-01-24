from typing import List, Dict, Any
from models.game_state import GameState
from models.character import Character
from services.game_manager import game_manager
from config import config


class ContextBuilder:
    """Build agent contexts based on game state and message history"""

    @staticmethod
    def build_dm_context(game_id: str) -> List[Dict[str, str]]:
        """Build DM context with full game state and message history"""
        game = game_manager.get_game(game_id)
        if not game:
            return []

        # System prompt
        board_state = game_manager.get_board_state_summary(game_id)

        system_prompt = f"""You are the Dungeon Master for this RPG adventure.

CURRENT GAME STATE:
{board_state}

STORY CONTEXT:
Narrative: {game.story.narrative_arc}
Current Scene: {game.story.current_scene}
Quest Objectives: {', '.join(game.story.quest_objectives)}

YOUR ROLE:
- Narrate the story and respond to player actions
- Use tools to update game state (spawn monsters, move characters, update attributes, etc.)
- Roll dice automatically every 3-7 turns or when needed
- Control all NPCs and enemies
- Keep the story engaging and appropriate for {game.config.adventure_length_minutes} minutes

AVAILABLE TOOLS:
You have access to tools for spawning monsters, moving characters, updating attributes, rolling dice, applying effects, changing scenes, and more.

Respond naturally to player actions and keep the adventure moving forward.
"""

        messages = [{"role": "system", "content": system_prompt}]

        # Add message history (last 40 turns)
        for msg in game.message_history[-config.MAX_TURNS_HISTORY:]:
            role = "assistant" if msg.sender.type == "dm" else "user"
            content = f"[{msg.sender.name}]: {msg.content}"
            messages.append({"role": role, "content": content})

        return messages

    @staticmethod
    def build_npc_context(game_id: str, character_id: str) -> List[Dict[str, str]]:
        """Build NPC/Companion context with their perspective"""
        game = game_manager.get_game(game_id)
        if not game or character_id not in game.characters:
            return []

        character = game.characters[character_id]

        # System prompt
        system_prompt = f"""{character.system_prompt}

YOUR STATE:
"""
        # Add visible attributes
        for attr_name, attr in character.attributes.items():
            if attr.max:
                system_prompt += f"- {attr_name}: {attr.current}/{attr.max}\n"
            else:
                system_prompt += f"- {attr_name}: {attr.current}\n"

        # Add private DM message if exists
        if character.private_dm_message:
            system_prompt += f"\nPRIVATE INFO FROM DM:\n{character.private_dm_message}\n"

        # Add memory context
        system_prompt += "\nYou can use the 'remember' tool to save important information and 'recall_memory' to retrieve it."
        system_prompt += "\nYou can use 'consider_ending_conversation' if you want to pause the conversation."

        messages = [{"role": "system", "content": system_prompt}]

        # Add message history (only messages directed to or mentioning this character)
        for msg in game.message_history[-config.MAX_TURNS_HISTORY:]:
            # Check if this character should see this message
            is_recipient = any(r.id == character_id for r in msg.recipients)
            is_public = msg.visibility == "public"

            if is_recipient or is_public:
                role = "assistant" if msg.sender.id == character_id else "user"
                content = f"[{msg.sender.name}]: {msg.content}"
                messages.append({"role": role, "content": content})

        return messages

    @staticmethod
    def get_visible_characters(game: GameState, viewing_character_id: str) -> List[Character]:
        """Get characters visible to a specific character (allies only, no inventory)"""
        viewer = game.characters.get(viewing_character_id)
        if not viewer:
            return []

        visible = []
        for char_id, char in game.characters.items():
            if char_id == viewing_character_id:
                continue

            # Only show companions and friendly NPCs
            if char.type in ["companion", "npc"]:
                # Create a copy without inventory
                char_copy = char.model_copy()
                char_copy.inventory = []
                visible.append(char_copy)

        return visible


context_builder = ContextBuilder()
