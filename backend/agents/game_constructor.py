import uuid
import json
from typing import Dict, Any

from config import config
from services.openrouter_client import openrouter_client
from services.game_manager import game_manager
from services.image_service import image_service
from websocket.connection_manager import connection_manager
from models.character import Character, CharacterType, Attribute, AttributeType
from models.item import Item, ItemRarity
from models.monster import Monster, MonsterBehavior, CombatStats
from models.game_state import Location, DynamicControl
from tools.gc_tools import GC_TOOLS


class GameConstructor:
    def __init__(self, game_id: str):
        self.game_id = game_id
        self.game = game_manager.get_game(game_id)
        self.conversation_history = []

    async def run(self):
        """Run the Game Constructor agent through all 7 tasks"""
        try:
            if not self.game:
                print(f"ERROR: Game {self.game_id} not found in game_manager")
                return

            await connection_manager.send_agent_status("Game Constructor", "Starting setup")

            system_prompt = self._build_system_prompt()
            self.conversation_history.append({
                "role": "system",
                "content": system_prompt
            })

            # Initial user message
            user_message = self._build_initial_message()
            self.conversation_history.append({
                "role": "user",
                "content": user_message
            })

            # Run agent loop
            # Increased to 150 to allow time for creating all 50 items
            max_turns = 150
            turn = 0

            while turn < max_turns:
                turn += 1

                # Update agent status
                status = await self._get_current_task_status()
                await connection_manager.send_agent_status("Game Constructor", status)

                # Make API call
                response = await openrouter_client.chat_completion(
                    model=config.GC_MODEL,
                    messages=self.conversation_history,
                    tools=GC_TOOLS,
                    temperature=0.8
                )

                if "choices" not in response or len(response["choices"]) == 0:
                    break

                choice = response["choices"][0]
                message = choice["message"]

                # Add assistant message to history
                self.conversation_history.append(message)

                # Check for tool calls
                if message.get("tool_calls"):
                    for tool_call in message["tool_calls"]:
                        function_name = tool_call["function"]["name"]
                        arguments = json.loads(tool_call["function"]["arguments"])

                        # Execute tool
                        result = await self._execute_tool(function_name, arguments)

                        # Add tool result to history
                        self.conversation_history.append({
                            "role": "tool",
                            "tool_call_id": tool_call["id"],
                            "content": json.dumps(result)
                        })

                        # Check if setup is complete
                        if function_name == "finalize_setup":
                            self.game.gc_setup_complete = True
                            self.game.game_started = True
                            game_manager.save_game(self.game_id)
                            await connection_manager.send_game_state_update(self.game.model_dump())
                            await connection_manager.send_agent_status("Game Constructor", "Setup complete!")
                            return

                # If no tool calls and has content, agent is planning/thinking
                elif message.get("content"):
                    # Agent is in planning phase, continue
                    self.conversation_history.append({
                        "role": "user",
                        "content": "Continue with the next task. Remember to write a plan before execution."
                    })

                # Save progress periodically
                if turn % 5 == 0:
                    game_manager.save_game(self.game_id)
                    await connection_manager.send_game_state_update(self.game.model_dump())

            await connection_manager.send_agent_status("Game Constructor", "Completed setup")

        except Exception as e:
            print(f"ERROR in Game Constructor: {e}")
            import traceback
            traceback.print_exc()
            await connection_manager.send_agent_status("Game Constructor", f"Error: {str(e)}")

    def _build_system_prompt(self) -> str:
        return f"""You are the Game Constructor for an AI-driven tabletop RPG.

EFFICIENCY IS CRITICAL: You have a limited number of turns. Minimize planning, maximize tool calls.

You MUST complete ALL 7 tasks with EXACT quantities:
1. Story: 1x create_story
2. NPCs: {self.game.config.party_size or 2}x create_npc
3. Monsters: 10x create_monster (BATCH THESE - do all 10 in one response)
4. Locations: 5+x create_location (BATCH THESE)
5. Assets: Optional
6. Controls: 5x create_control (BATCH THESE - unique labels only)
7. Items: 50x create_item (BATCH IN GROUPS OF 10 - do 10 items per response, 5 responses total)

BATCHING STRATEGY FOR EFFICIENCY:
- Make MULTIPLE tool calls in a SINGLE response when possible
- Example: Call create_item 10 times in one response, repeat 5 times = 50 items
- DON'T plan each item individually - just execute create_item with different names/descriptions
- The system gives you "remaining: X" feedback - use it to track progress

CRITICAL: After 50 items, 10 monsters, 5 controls, {self.game.config.party_size or 2} NPCs, call finalize_setup.

Theme: {self.game.config.theme or 'fantasy'}
Adventure Length: {self.game.config.adventure_length_minutes} minutes
"""

    def _build_initial_message(self) -> str:
        party_size = self.game.config.party_size or 2
        return f"""Create a complete game world based on these preferences:

Theme: {self.game.config.theme or 'fantasy adventure'}
Adventure Length: {self.game.config.adventure_length_minutes} minutes
Party Size: {self.game.config.party_size or 'flexible'}
Player Background: {self.game.config.player_background or 'none provided'}

You MUST complete this checklist. After each task, I will confirm completion:

CHECKLIST:
[ ] Task 1: Create Story (1x create_story call with narrative_arc, quest_objectives, story_beats)
[ ] Task 2: Create {party_size} NPCs (call create_npc exactly {party_size} times)
[ ] Task 3: Create 10 Monsters (call create_monster exactly 10 times)
[ ] Task 4: Create 5+ Locations (call create_location at least 5 times)
[ ] Task 5: Create Assets (optional, but recommended)
[ ] Task 6: Create 5 Unique Controls (call create_control exactly 5 times, NO duplicates)
[ ] Task 7: Create 50 Items (call create_item exactly 50 times)
[ ] Task 8: Finalize Setup (1x finalize_setup call with dm_avatar_description)

IMPORTANT FOR TASK 7 (Items):
You MUST create exactly 50 items. The system will tell you "remaining: X" after each item.
Continue calling create_item until "remaining: 0".

Begin with Task 1: Create the story. Write your plan first, then execute.
"""

    async def _get_current_task_status(self) -> str:
        """Generate a quick status for what the GC is currently doing"""
        # Simple heuristic based on game state
        if not self.game.story.narrative_arc:
            return "Planning story creation"
        elif len([c for c in self.game.characters.values() if c.type == CharacterType.NPC]) < (self.game.config.party_size or 2):
            return "Creating recruitable NPCs"
        elif len(self.game.codex.monsters) < 10:
            return "Creating monster codex"
        elif len(self.game.map.locations) == 0:
            return "Designing map locations"
        elif len(self.game.assets) < 5:
            return "Creating game assets"
        elif len(self.game.dynamic_controls) < 5:
            return "Building dynamic controls"
        elif len(self.game.codex.items) < 50:
            return "Populating item codex"
        else:
            return "Finalizing game setup"

    async def _execute_tool(self, function_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a GC tool and update game state"""
        try:
            if function_name == "create_story":
                self.game.story.narrative_arc = arguments["narrative_arc"]
                self.game.story.quest_objectives = arguments.get("quest_objectives", [])
                self.game.story.story_beats = arguments.get("story_beats", [])

                # Set initial scene
                if self.game.story.quest_objectives:
                    self.game.story.current_scene = "The Adventure Begins"

                return {"success": True, "message": "Story created"}

            elif function_name == "create_npc":
                npc_id = f"npc_{uuid.uuid4().hex[:8]}"
                npc = Character(
                    id=npc_id,
                    name=arguments["name"],
                    type=CharacterType.NPC,
                    system_prompt=arguments["system_prompt"],
                    private_dm_message=arguments.get("private_dm_message"),
                    attributes={
                        "health": Attribute(current=100, max=100, type=AttributeType.STANDARD),
                        "money": Attribute(current=0, type=AttributeType.STANDARD)
                    },
                    memory_file=f"memories/{npc_id}.txt"
                )

                # Add initial state attributes
                if "initial_state" in arguments:
                    for key, value in arguments["initial_state"].items():
                        if key not in npc.attributes:
                            npc.attributes[key] = Attribute(current=value, type=AttributeType.CUSTOM)

                # Generate avatar
                avatar_description = arguments.get("avatar_description", f"{arguments['name']}, the character")
                npc.avatar_url = await image_service.generate_and_save_avatar(avatar_description, arguments["name"])

                self.game.characters[npc_id] = npc

                return {"success": True, "npc_id": npc_id}

            elif function_name == "create_monster":
                monster_id = f"monster_{uuid.uuid4().hex[:8]}"
                monster = Monster(
                    id=monster_id,
                    name=arguments["name"],
                    description=arguments["description"],
                    behavior=MonsterBehavior(arguments.get("behavior", "neutral")),
                    loot_table=arguments.get("loot_table", []),
                    combat_stats=CombatStats(**arguments.get("stats", {}))
                )

                # Add health attribute
                if "health" in arguments["stats"]:
                    health_val = arguments["stats"]["health"]
                    monster.attributes["health"] = Attribute(
                        current=health_val,
                        max=health_val,
                        type=AttributeType.STANDARD
                    )

                # Generate monster icon
                icon_description = arguments.get("icon_description", f"{arguments['name']}, monster")
                monster.icon_url = await image_service.generate_and_save_icon(icon_description, "monster")

                self.game.codex.monsters.append(monster)
                return {"success": True, "monster_id": monster_id}

            elif function_name == "create_item":
                item_id = f"item_{uuid.uuid4().hex[:8]}"
                item = Item(
                    id=item_id,
                    name=arguments["name"],
                    description=arguments["description"],
                    properties=arguments.get("properties", {}),
                    rarity=ItemRarity(arguments.get("rarity", "common")),
                    sell_value=arguments.get("sell_value", 0)
                )

                self.game.codex.items.append(item)
                total_items = len(self.game.codex.items)
                return {
                    "success": True,
                    "item_id": item_id,
                    "total_items": total_items,
                    "remaining": 50 - total_items
                }

            elif function_name == "create_location":
                location_id = f"loc_{uuid.uuid4().hex[:8]}"
                location = Location(
                    id=location_id,
                    name=arguments["name"],
                    description=arguments["description"]
                )

                # Generate background image
                bg_description = arguments.get("background_description", arguments["description"])
                location.background_url = await image_service.generate_and_save_background(bg_description, arguments["name"])

                self.game.map.locations.append(location)

                # Set as current location if first one
                if len(self.game.map.locations) == 1:
                    self.game.map.current_location = location_id
                    self.game.map.background_url = location.background_url

                return {"success": True, "location_id": location_id}

            elif function_name == "create_control":
                # Check for duplicate labels
                label = arguments["label"]
                if any(c.label == label for c in self.game.dynamic_controls):
                    return {
                        "success": False,
                        "error": f"Control with label '{label}' already exists. Create a unique control instead."
                    }

                control_id = f"ctrl_{uuid.uuid4().hex[:8]}"
                control = DynamicControl(
                    id=control_id,
                    type=arguments["type"],
                    label=arguments["label"],
                    description=arguments.get("description"),
                    config=arguments.get("config", {})
                )

                self.game.dynamic_controls.append(control)
                return {"success": True, "control_id": control_id, "total_controls": len(self.game.dynamic_controls)}

            elif function_name == "finalize_setup":
                # Validate all tasks are complete
                errors = []

                if len(self.game.codex.items) < 50:
                    errors.append(f"Only {len(self.game.codex.items)} items created (need 50)")

                if len(self.game.dynamic_controls) < 5:
                    errors.append(f"Only {len(self.game.dynamic_controls)} controls created (need 5)")

                if len(self.game.codex.monsters) < 10:
                    errors.append(f"Only {len(self.game.codex.monsters)} monsters created (need 10)")

                npc_count = len([c for c in self.game.characters.values() if c.type == CharacterType.NPC])
                required_npcs = self.game.config.party_size or 2
                if npc_count < required_npcs:
                    errors.append(f"Only {npc_count} NPCs created (need {required_npcs})")

                if errors:
                    return {
                        "success": False,
                        "error": "Cannot finalize - tasks incomplete: " + "; ".join(errors)
                    }

                # Generate DM avatar
                dm_avatar_description = arguments.get("dm_avatar_description", "Dungeon Master, wise storyteller")
                self.game.dm_state.avatar_url = await image_service.generate_and_save_avatar(dm_avatar_description, "DM")
                return {"success": True, "message": "Game setup finalized - all tasks complete!"}

            return {"success": False, "error": "Unknown tool"}

        except Exception as e:
            return {"success": False, "error": str(e)}


async def run_game_constructor(game_id: str):
    """Entry point to run Game Constructor"""
    gc = GameConstructor(game_id)
    await gc.run()
