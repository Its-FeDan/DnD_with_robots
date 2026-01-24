import json
from pathlib import Path
from typing import Dict, Any

from config import config
from services.openrouter_client import openrouter_client
from services.game_manager import game_manager
from services.context_builder import context_builder
from websocket.connection_manager import connection_manager
from models.message import Message, MessageSender, MessageVisibility
from tools.npc_tools import NPC_TOOLS


class NPCAgent:
    def __init__(self, game_id: str, character_id: str):
        self.game_id = game_id
        self.character_id = character_id
        self.game = game_manager.get_game(game_id)
        self.character = self.game.characters.get(character_id) if self.game else None

    async def process_message(self, incoming_message: str):
        """Process a message directed to this NPC"""
        if not self.character:
            return

        # Check if considering ending conversation
        if self.character.considering_ending:
            # Special prompt to decide whether to respond
            response = await self._decide_to_respond(incoming_message)

            if response.lower().strip() == "no":
                # Don't respond, just update context
                self.character.considering_ending = False
                return
            else:
                # Respond and reset flag
                self.character.considering_ending = False
                await self._send_message(response)
                return

        # Normal processing
        messages = context_builder.build_npc_context(self.game_id, self.character_id)

        # Add incoming message
        messages.append({
            "role": "user",
            "content": incoming_message
        })

        # Update agent status
        await connection_manager.send_agent_status(
            self.character.name,
            "Thinking about response"
        )

        # Generate response
        response = await openrouter_client.chat_completion(
            model=config.NPC_MODEL,
            messages=messages,
            tools=NPC_TOOLS,
            temperature=0.8
        )

        if "choices" not in response or len(response["choices"]) == 0:
            return

        choice = response["choices"][0]
        message = choice["message"]

        # Check for tool calls
        if message.get("tool_calls"):
            for tool_call in message["tool_calls"]:
                function_name = tool_call["function"]["name"]
                arguments = json.loads(tool_call["function"]["arguments"])

                await self._execute_tool(function_name, arguments)

            # If considering ending, don't send message yet
            if self.character.considering_ending:
                return

        # Send response content
        if message.get("content"):
            await self._send_message(message["content"])

        await connection_manager.send_agent_status(self.character.name, "")

    async def _decide_to_respond(self, incoming_message: str) -> str:
        """Special prompt when considering ending conversation"""
        messages = [{
            "role": "system",
            "content": f"On the previous turn, you decided to consider ending this chat. Do you want to reply to the following message?\n\nMessage: {incoming_message}\n\nAnswer with 'no' or your response:"
        }]

        response = await openrouter_client.chat_completion(
            model=config.NPC_MODEL,
            messages=messages,
            temperature=0.7,
            max_tokens=500
        )

        if "choices" in response and len(response["choices"]) > 0:
            return response["choices"][0]["message"]["content"]

        return "no"

    async def _send_message(self, content: str):
        """Send message to chat"""
        msg = Message(
            id=f"msg_{self.character_id}_{len(self.game.message_history)}",
            sender=MessageSender(
                id=self.character_id,
                name=self.character.name,
                type=self.character.type.value
            ),
            recipients=[],
            content=content,
            visibility=MessageVisibility.PUBLIC
        )

        self.game.message_history.append(msg)
        game_manager.trim_message_history(self.game_id)

        # Broadcast message
        await connection_manager.send_game_state_update(self.game.model_dump())

    async def _execute_tool(self, function_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Execute NPC tool"""
        try:
            if function_name == "remember":
                memory = arguments["memory"]

                # Write to memory file
                memory_path = Path(config.MEMORIES_DIR) / self.character.memory_file

                with open(memory_path, 'a') as f:
                    f.write(f"\n{memory}")

                return {"success": True}

            elif function_name == "recall_memory":
                # Read from memory file
                memory_path = Path(config.MEMORIES_DIR) / self.character.memory_file

                if memory_path.exists():
                    with open(memory_path, 'r') as f:
                        memories = f.read()
                    return {"success": True, "memories": memories}

                return {"success": True, "memories": "No memories yet."}

            elif function_name == "consider_ending_conversation":
                self.character.considering_ending = True
                return {"success": True, "message": "Conversation paused"}

            return {"success": False, "error": "Unknown tool"}

        except Exception as e:
            return {"success": False, "error": str(e)}


async def process_npc_message(game_id: str, character_id: str, message: str):
    """Entry point to process NPC message"""
    npc = NPCAgent(game_id, character_id)
    await npc.process_message(message)
