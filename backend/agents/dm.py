import uuid
import json
import random
from typing import Dict, Any
from datetime import datetime

from config import config
from services.openrouter_client import openrouter_client
from services.game_manager import game_manager
from services.image_service import image_service
from services.context_builder import context_builder
from websocket.connection_manager import connection_manager
from models.character import Character, CharacterType, Attribute, AttributeType, Position, InventoryItem, ActiveEffect
from models.game_state import Asset
from models.message import Message, MessageSender, MessageRecipient, MessageVisibility
from tools.dm_tools import DM_TOOLS


class DMAgent:
    def __init__(self, game_id: str):
        self.game_id = game_id
        self.game = game_manager.get_game(game_id)

    async def process_turn(self):
        """Process DM turn after player ends their turn"""
        if not self.game:
            return

        # Update dice roll counter
        self.game.dm_state.dice_auto_roll_counter += 1

        # Auto dice roll every 3-7 turns
        if self.game.dm_state.dice_auto_roll_counter >= random.randint(3, 7):
            await self._auto_dice_roll()
            self.game.dm_state.dice_auto_roll_counter = 0

        # Build DM context
        messages = context_builder.build_dm_context(self.game_id)

        # Add prompt to respond
        messages.append({
            "role": "user",
            "content": "Respond to the player's action and continue the story. Use tools as needed to update the game state."
        })

        await connection_manager.send_agent_status("DM", "Processing turn")

        message_id = f"msg_{uuid.uuid4().hex[:8]}"
        narration_parts = []

        try:
            print(f"DM: Starting response generation for game {self.game_id}")
            for _ in range(8):
                response = await openrouter_client.chat_completion(
                    model=config.DM_MODEL,
                    messages=messages,
                    tools=DM_TOOLS,
                    stream=False,
                    temperature=0.8
                )

                if "choices" not in response or not response["choices"]:
                    break

                message = response["choices"][0]["message"]
                messages.append(message)

                content = message.get("content") or ""
                if content:
                    narration_parts.append(content)
                    await connection_manager.stream_message(message_id, content)

                tool_calls = message.get("tool_calls") or []
                if not tool_calls:
                    break

                for tool_call in tool_calls:
                    function = tool_call.get("function") or {}
                    name = function.get("name")
                    raw_args = function.get("arguments") or "{}"
                    arguments = json.loads(raw_args) if isinstance(raw_args, str) else raw_args
                    result = await self._execute_tool(name, arguments)
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.get("id", ""),
                        "content": json.dumps(result)
                    })

            print(f"DM: Response complete. Parts: {len(narration_parts)}")

        except Exception as e:
            print(f"DM error: {e}")
            import traceback
            traceback.print_exc()
            if not narration_parts:
                narration_parts.append("The DM hesitates... (the story could not be generated this turn)")

        full_content = "\n\n".join(narration_parts).strip()
        if full_content:
            self.game.message_history.append(Message(
                id=message_id,
                sender=MessageSender(id="dm", name="DM", type="dm"),
                recipients=[],
                content=full_content,
                visibility=MessageVisibility.PUBLIC
            ))

        await connection_manager.broadcast({
            "type": "message_complete",
            "message_id": message_id
        })

        # Update board state timestamp
        self.game.dm_state.last_board_update = datetime.utcnow().isoformat() + "Z"

        # Save game and broadcast state
        game_manager.save_game(self.game_id)
        await connection_manager.send_game_state_update(self.game.model_dump())

        await connection_manager.send_agent_status("DM", "")

    async def _auto_dice_roll(self):
        """Automatically roll dice"""
        num_dice = 1
        sides = 20
        roll = random.randint(1, sides)

        # Create a message about the dice roll
        dice_message = Message(
            id=f"msg_{uuid.uuid4().hex[:8]}",
            sender=MessageSender(id="dm", name="DM", type="dm"),
            recipients=[],
            content=f"🎲 Automatic dice roll: {roll} (d{sides})",
            visibility=MessageVisibility.PUBLIC
        )

        self.game.message_history.append(dice_message)

        await connection_manager.broadcast({
            "type": "dice_roll",
            "num_dice": num_dice,
            "sides": sides,
            "result": roll
        })

    async def _execute_tool(self, function_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a DM tool and update game state"""
        try:
            if function_name == "spawn_monster":
                monster_template = next(
                    (m for m in self.game.codex.monsters if m.id == arguments["monster_id"]),
                    None
                )

                if not monster_template:
                    return {"success": False, "error": "Monster not found"}

                # Create enemy character from monster
                enemy_id = f"enemy_{uuid.uuid4().hex[:8]}"
                enemy = Character(
                    id=enemy_id,
                    name=arguments.get("custom_name", monster_template.name),
                    type=CharacterType.ENEMY,
                    attributes=monster_template.attributes.copy(),
                    position=Position(**arguments["position"]),
                    icon_url=monster_template.icon_url
                )

                self.game.characters[enemy_id] = enemy
                return {"success": True, "enemy_id": enemy_id}

            elif function_name == "move_character":
                char_id = arguments["character_id"]
                if char_id in self.game.characters:
                    self.game.characters[char_id].position = Position(**arguments["position"])
                    return {"success": True}
                return {"success": False, "error": "Character not found"}

            elif function_name == "spawn_asset":
                asset_id = f"asset_{uuid.uuid4().hex[:8]}"
                asset = Asset(
                    id=asset_id,
                    type=arguments["asset_type"],
                    name=arguments["name"],
                    position=arguments["position"]
                )
                self.game.assets.append(asset)
                return {"success": True, "asset_id": asset_id}

            elif function_name == "spawn_npc":
                npc_id = f"npc_{uuid.uuid4().hex[:8]}"
                npc = Character(
                    id=npc_id,
                    name=arguments["name"],
                    type=CharacterType.NPC,
                    system_prompt=arguments["system_prompt"],
                    position=Position(**arguments["position"]) if arguments.get("position") else None,
                    attributes={
                        "health": Attribute(current=100, max=100, type=AttributeType.STANDARD),
                        "money": Attribute(current=0, type=AttributeType.STANDARD)
                    },
                    memory_file=f"memories/{npc_id}.txt"
                )

                # Add initial attributes
                if "initial_attributes" in arguments:
                    for key, value in arguments["initial_attributes"].items():
                        if key not in npc.attributes:
                            npc.attributes[key] = Attribute(current=value, type=AttributeType.CUSTOM)

                avatar_description = arguments.get("avatar_description", arguments["name"])
                npc.avatar_url = await image_service.generate_and_save_avatar(avatar_description, arguments["name"])

                self.game.characters[npc_id] = npc
                return {"success": True, "npc_id": npc_id}

            elif function_name == "add_item_to_inventory":
                char_id = arguments["character_id"]
                item_id = arguments["item_id"]
                quantity = arguments.get("quantity", 1)

                if char_id in self.game.characters:
                    char = self.game.characters[char_id]

                    # Check if item already in inventory
                    existing = next((i for i in char.inventory if i.item_id == item_id), None)
                    if existing:
                        existing.quantity += quantity
                    else:
                        char.inventory.append(InventoryItem(item_id=item_id, quantity=quantity))

                    return {"success": True}
                return {"success": False, "error": "Character not found"}

            elif function_name == "remove_item_from_inventory":
                char_id = arguments["character_id"]
                item_id = arguments["item_id"]
                quantity = arguments.get("quantity", 1)

                if char_id in self.game.characters:
                    char = self.game.characters[char_id]
                    existing = next((i for i in char.inventory if i.item_id == item_id), None)

                    if existing:
                        existing.quantity -= quantity
                        if existing.quantity <= 0:
                            char.inventory.remove(existing)
                        return {"success": True}

                    return {"success": False, "error": "Item not in inventory"}
                return {"success": False, "error": "Character not found"}

            elif function_name == "update_attribute":
                char_id = arguments["character_id"]
                attr_name = arguments["attribute_name"]
                value = arguments["value"]
                operation = arguments["operation"]

                if char_id in self.game.characters:
                    char = self.game.characters[char_id]

                    if attr_name in char.attributes:
                        attr = char.attributes[attr_name]

                        if operation == "set":
                            attr.current = value
                        elif operation == "add":
                            attr.current += value
                        elif operation == "subtract":
                            attr.current -= value

                        # Clamp to max if exists
                        if attr.max and attr.current > attr.max:
                            attr.current = attr.max
                        if attr.current < 0:
                            attr.current = 0

                        return {"success": True}

                    return {"success": False, "error": "Attribute not found"}
                return {"success": False, "error": "Character not found"}

            elif function_name == "roll_dice":
                num_dice = arguments.get("num_dice", 1)
                sides = arguments.get("sides", 20)
                modifier = arguments.get("modifier", 0)
                purpose = arguments["purpose"]

                rolls = [random.randint(1, sides) for _ in range(num_dice)]
                total = sum(rolls) + modifier

                result_msg = f"🎲 Rolled {num_dice}d{sides}"
                if modifier != 0:
                    result_msg += f" + {modifier}" if modifier > 0 else f" - {abs(modifier)}"
                result_msg += f" for {purpose}: {rolls} = {total}"

                return {"success": True, "rolls": rolls, "total": total, "message": result_msg}

            elif function_name == "whisper":
                # Create whisper message
                whisper_msg = Message(
                    id=f"msg_{uuid.uuid4().hex[:8]}",
                    sender=MessageSender(id="dm", name="DM", type="dm"),
                    recipients=[MessageRecipient(id=r, type="character") for r in arguments["recipient_ids"]],
                    content=arguments["message"],
                    visibility=MessageVisibility.WHISPER
                )

                self.game.message_history.append(whisper_msg)
                return {"success": True}

            elif function_name == "apply_effect":
                char_id = arguments["character_id"]
                effect_name = arguments["effect_name"]
                duration = arguments["duration_turns"]
                description = arguments.get("effect_description", "")

                if char_id in self.game.characters:
                    effect = ActiveEffect(
                        effect_id=f"eff_{uuid.uuid4().hex[:8]}",
                        name=effect_name,
                        duration_turns=duration,
                        effect_description=description
                    )

                    self.game.characters[char_id].active_effects.append(effect)
                    return {"success": True}

                return {"success": False, "error": "Character not found"}

            elif function_name == "update_scene":
                location_id = arguments["location_id"]
                description = arguments["description"]

                # Find location
                location = next((l for l in self.game.map.locations if l.id == location_id), None)

                if location:
                    self.game.map.current_location = location_id
                    self.game.story.current_scene = location.name
                    return {"success": True}

                return {"success": False, "error": "Location not found"}

            return {"success": False, "error": "Unknown tool"}

        except Exception as e:
            return {"success": False, "error": str(e)}


async def run_dm_turn(game_id: str):
    """Entry point to run DM turn"""
    dm = DMAgent(game_id)
    await dm.process_turn()
