# AI-Driven Tabletop RPG Specification

## Overview
An AI-driven tabletop-inspired RPG adventure featuring multiple AI agents (Game Constructor, DM, NPCs, and companions) that create and manage a dynamic story-driven experience.

## Attribute System
The game features a versatile attribute system for tracking character state:

### Attribute Types
1. **Health** - Always present in any setting
2. **Money/Currency** - Always present in any setting
3. **Custom Attributes** - Setting-specific (e.g., mana, phaser ammo, stamina, etc.)

All characters (player, companions, NPCs, enemies) use this attribute system.

## Initial Setup UI

### Interface
- Web-based interface
- Simple form for game initialization

### Player Configuration Options
1. **Adventure Length** (required)
   - Input in minutes
   - Default: 20 minutes

2. **Party Members** (optional)
   - Number of desired party members

3. **Adventure Theme** (optional)
   - Setting/genre of the adventure

4. **Character Background** (optional)
   - Player's backstory

## Game Constructor Agent

### Responsibilities
The Game Constructor agent initializes the game world using function tool calls (OpenAI-style).

### Creation Tasks
For each task below, the agent must:
- Write a plan before execution
- Be given ample turns to complete the task

#### 1. Story Creation
- Generate main narrative arc
- Define quest objectives
- Create story beats based on adventure length

#### 2. Pre-written Recruitable NPCs
Each NPC includes:
- System prompt
- Inventory state
- Health and general player state
- Initial context:
  - Recap of their state
  - Private message from the DM
  - Free context aside from system prompt

#### 3. Enemies
- Create a 10-entry monster codex
- DM can pick from this codex during gameplay

#### 4. Map Backgrounds
- Generate appropriate map settings
- Visual descriptions for different locations

#### 5. Assets
- Game objects, items, and environmental elements

#### 6. Dynamic Controls
- Create 5 interactive UI controls in the game interface
- Control types: sliders, buttons, switches, radio buttons, etc.
- Controls are game/setting-specific (e.g., "Magic Intensity", "Danger Level", "Time of Day")
- Placed in dedicated controls area in UI

#### 7. Item Codex
- Create 50 inventory items for the game world
- Items should be setting-appropriate
- Each item includes:
  - Name and description
  - Properties/effects
  - Rarity/value
- Items can be added to any character's inventory by player or DM

## DM (Dungeon Master) Agent

### Interface
- Chatbox with player
- Generated avatar (created by Game Constructor)

### Communication
- DM messages broadcast to everyone by default
- Has tool to whisper to individual players/companions

### Function Tool Calls
The DM has access to UI manipulation tools:
- Spawn monsters on the map (from the monster codex)
- Move players
- Spawn assets
- Spawn NPCs (with their own player state)
- Control game flow
- Roll dice (manual or automatic)
- Add/remove items from character inventories

### Dice Rolling System
- DM has access to dice rolling tool
- **Automatic rolls**: Triggered randomly every 3-7 turns (from DM's perspective)
- **Manual rolls**: DM can intentionally invoke when needing random outcome to resolve actions
- Dice results visible to all players and used for game mechanics

## Function Tool Definitions

### DM Tools

#### spawn_monster
```json
{
  "name": "spawn_monster",
  "description": "Spawn a monster from the codex onto the map",
  "parameters": {
    "type": "object",
    "properties": {
      "monster_id": {"type": "string", "description": "ID from monster codex"},
      "position": {
        "type": "object",
        "properties": {
          "x": {"type": "number"},
          "y": {"type": "number"}
        }
      },
      "custom_name": {"type": "string", "description": "Optional custom name"}
    },
    "required": ["monster_id", "position"]
  }
}
```

#### move_character
```json
{
  "name": "move_character",
  "description": "Move a character to a new position on the map",
  "parameters": {
    "type": "object",
    "properties": {
      "character_id": {"type": "string"},
      "position": {
        "type": "object",
        "properties": {
          "x": {"type": "number"},
          "y": {"type": "number"}
        }
      }
    },
    "required": ["character_id", "position"]
  }
}
```

#### spawn_asset
```json
{
  "name": "spawn_asset",
  "description": "Spawn a prop or asset on the map",
  "parameters": {
    "type": "object",
    "properties": {
      "asset_type": {"type": "string", "description": "Type of asset (prop, obstacle, etc.)"},
      "name": {"type": "string"},
      "position": {
        "type": "object",
        "properties": {
          "x": {"type": "number"},
          "y": {"type": "number"}
        }
      },
      "icon_description": {"type": "string", "description": "Description for icon generation"}
    },
    "required": ["asset_type", "name", "position"]
  }
}
```

#### spawn_npc
```json
{
  "name": "spawn_npc",
  "description": "Create and spawn a new NPC",
  "parameters": {
    "type": "object",
    "properties": {
      "name": {"type": "string"},
      "description": {"type": "string"},
      "system_prompt": {"type": "string"},
      "initial_attributes": {"type": "object"},
      "position": {"type": "object"},
      "avatar_description": {"type": "string"}
    },
    "required": ["name", "system_prompt", "position"]
  }
}
```

#### add_item_to_inventory
```json
{
  "name": "add_item_to_inventory",
  "description": "Add an item to a character's inventory",
  "parameters": {
    "type": "object",
    "properties": {
      "character_id": {"type": "string"},
      "item_id": {"type": "string"},
      "quantity": {"type": "number", "default": 1}
    },
    "required": ["character_id", "item_id"]
  }
}
```

#### remove_item_from_inventory
```json
{
  "name": "remove_item_from_inventory",
  "description": "Remove an item from a character's inventory",
  "parameters": {
    "type": "object",
    "properties": {
      "character_id": {"type": "string"},
      "item_id": {"type": "string"},
      "quantity": {"type": "number", "default": 1}
    },
    "required": ["character_id", "item_id"]
  }
}
```

#### update_attribute
```json
{
  "name": "update_attribute",
  "description": "Update a character's attribute (health, mana, etc.)",
  "parameters": {
    "type": "object",
    "properties": {
      "character_id": {"type": "string"},
      "attribute_name": {"type": "string"},
      "value": {"type": "number"},
      "operation": {"type": "string", "enum": ["set", "add", "subtract"]}
    },
    "required": ["character_id", "attribute_name", "value", "operation"]
  }
}
```

#### roll_dice
```json
{
  "name": "roll_dice",
  "description": "Roll dice for random outcomes",
  "parameters": {
    "type": "object",
    "properties": {
      "num_dice": {"type": "number", "default": 1},
      "sides": {"type": "number", "default": 20},
      "modifier": {"type": "number", "default": 0},
      "purpose": {"type": "string", "description": "What the roll is for"}
    },
    "required": ["purpose"]
  }
}
```

#### whisper
```json
{
  "name": "whisper",
  "description": "Send a private message to specific character(s)",
  "parameters": {
    "type": "object",
    "properties": {
      "recipient_ids": {
        "type": "array",
        "items": {"type": "string"}
      },
      "message": {"type": "string"}
    },
    "required": ["recipient_ids", "message"]
  }
}
```

#### apply_effect
```json
{
  "name": "apply_effect",
  "description": "Apply a status effect to a character",
  "parameters": {
    "type": "object",
    "properties": {
      "character_id": {"type": "string"},
      "effect_name": {"type": "string"},
      "duration_turns": {"type": "number"},
      "effect_description": {"type": "string"}
    },
    "required": ["character_id", "effect_name", "duration_turns"]
  }
}
```

#### update_scene
```json
{
  "name": "update_scene",
  "description": "Change the current scene/location",
  "parameters": {
    "type": "object",
    "properties": {
      "location_id": {"type": "string"},
      "description": {"type": "string"},
      "background_description": {"type": "string", "description": "For background generation if needed"}
    },
    "required": ["location_id", "description"]
  }
}
```

### NPC/Companion Tools

#### remember
```json
{
  "name": "remember",
  "description": "Write something to persistent memory file",
  "parameters": {
    "type": "object",
    "properties": {
      "memory": {"type": "string", "description": "What to remember"}
    },
    "required": ["memory"]
  }
}
```

#### recall_memory
```json
{
  "name": "recall_memory",
  "description": "Read from persistent memory file",
  "parameters": {
    "type": "object",
    "properties": {}
  }
}
```

#### consider_ending_conversation
```json
{
  "name": "consider_ending_conversation",
  "description": "Signal that you might want to stop responding for now",
  "parameters": {
    "type": "object",
    "properties": {
      "reason": {"type": "string", "description": "Why you want to pause"}
    }
  }
}
```

### Game Constructor Tools

#### create_story
```json
{
  "name": "create_story",
  "description": "Create the main story arc and objectives",
  "parameters": {
    "type": "object",
    "properties": {
      "narrative_arc": {"type": "string"},
      "quest_objectives": {"type": "array", "items": {"type": "string"}},
      "story_beats": {"type": "array", "items": {"type": "string"}}
    },
    "required": ["narrative_arc", "quest_objectives"]
  }
}
```

#### create_npc
```json
{
  "name": "create_npc",
  "description": "Create a recruitable NPC",
  "parameters": {
    "type": "object",
    "properties": {
      "name": {"type": "string"},
      "system_prompt": {"type": "string"},
      "initial_state": {"type": "object"},
      "private_dm_message": {"type": "string"},
      "avatar_description": {"type": "string"}
    },
    "required": ["name", "system_prompt", "initial_state"]
  }
}
```

#### create_monster
```json
{
  "name": "create_monster",
  "description": "Add a monster to the codex",
  "parameters": {
    "type": "object",
    "properties": {
      "name": {"type": "string"},
      "description": {"type": "string"},
      "stats": {"type": "object"},
      "behavior": {"type": "string"},
      "loot_table": {"type": "array"},
      "icon_description": {"type": "string"}
    },
    "required": ["name", "description", "stats"]
  }
}
```

#### create_item
```json
{
  "name": "create_item",
  "description": "Add an item to the codex",
  "parameters": {
    "type": "object",
    "properties": {
      "name": {"type": "string"},
      "description": {"type": "string"},
      "properties": {"type": "object"},
      "rarity": {"type": "string"},
      "sell_value": {"type": "number"}
    },
    "required": ["name", "description", "properties"]
  }
}
```

#### create_location
```json
{
  "name": "create_location",
  "description": "Create a map location",
  "parameters": {
    "type": "object",
    "properties": {
      "name": {"type": "string"},
      "description": {"type": "string"},
      "background_description": {"type": "string"}
    },
    "required": ["name", "description"]
  }
}
```

#### create_control
```json
{
  "name": "create_control",
  "description": "Create a dynamic UI control",
  "parameters": {
    "type": "object",
    "properties": {
      "type": {"type": "string", "enum": ["slider", "button", "switch", "radio"]},
      "label": {"type": "string"},
      "description": {"type": "string"},
      "config": {"type": "object"}
    },
    "required": ["type", "label", "config"]
  }
}
```

#### finalize_setup
```json
{
  "name": "finalize_setup",
  "description": "Signal that game setup is complete and ready to start",
  "parameters": {
    "type": "object",
    "properties": {
      "dm_avatar_description": {"type": "string"}
    },
    "required": ["dm_avatar_description"]
  }
}
```

## Inventory System

### Item Management
- All characters (player, companions, NPCs) have inventory slots
- Items from the 50-item codex (created by GC) can be added to any inventory
- DM can add/remove items using function tool calls
- Players can request items or trade with NPCs through dialogue

### Item Codex
- 50 pre-created items available in the game world
- Setting-appropriate items (e.g., fantasy: swords/potions, sci-fi: gadgets/energy cells)
- Items have properties, effects, and values
- Inventory visible in character UI

## Player Interaction System

### Chat Interface
Players can communicate via chatbox with:
- DM
- Individual companions
- Multiple companions simultaneously

### Message Routing
- Switchable message targets (DM, single companion, multiple companions)
- DM messages are broadcast to all
- DM can whisper to individual entities

### Companion System
- Companions have their own UI space (can be empty or occupied)
- Each companion maintains:
  - Player state
  - Inventory
  - Health and attributes
  - System prompt and context

## NPC System

### NPC Spawning
- DM can spawn NPCs dynamically during gameplay
- Each NPC maintains full player state

### NPC State
- Inventory
- Health and attributes
- System prompt
- Contextual information (state recap, DM messages)

## Turn Management System

### Player Turn
- Player controls chatbox and can send messages
- Can attach inventory items or custom UI elements to messages (signifies usage for that message)
- Can end turn with "End Turn" button
- On turn end → triggers DM turn

### Agent Responses
- Responses from AI models are streamed to UI in real-time
- If player sends a message during agent streaming, agent is cut off at that point
- Cut-off point is reflected in agent's context for next turn

### Turn Order
- Player turn → DM turn (after player ends turn)
- DM processes all preceding messages (even ones not directly @'d)
- DM controls all game state changes through function tool calls

## Agent Context Management

### What Each Agent Sees

#### Player
- Full board state summary (all characters, positions, effects)
- All chat messages
- Own inventory and attributes

#### DM
- Full board state summary with timestamp of last update
- ALL preceding messages (including whispers not directed to DM)
- Last 40 turns as sliding window
- Complete game state

#### Companions & NPCs
- Own character state (health, attributes, inventory)
- Allied character states (health, attributes, but NOT inventory)
- Custom attributes marked as "public" (mana, etc. can be public or private)
- Messages spoken to them (direct or whispered)
- Last 40 turns as sliding window
- Access to "remember" tool (writes to persistent memory file they can check later)

### NPC "Decide to Respond" Tool
- Agent can trigger this tool to potentially end conversation
- On next turn, agent receives special prompt:
  ```
  "On the previous turn, you decided to consider ending this chat, do you want to reply to the following message? {message}
  Answer with 'no' or your response:"
  ```
- If agent responds "no", their context stores "no" and they remain silent until talked to again
- If agent responds with text, that becomes their reply

## Board State Summary

The board state summary includes:
- Character positions on map
- Character health and attributes
- Active effects on characters
- All custom attributes set by DM
- Timestamp of last DM update
- Current scene/location description

## Technical Notes

### Technology Stack
- **Frontend**: React with Zustand state management
- **Backend**: Python FastAPI
- **AI Provider**: OpenRouter (grok-4.1-fast models)
- **Image Generation**: OpenRouter models
- **Real-time Communication**: WebSockets
- **State Management**:
  - Frontend: Zustand
  - Backend: In-memory dict with periodic JSON saves to disk

### AI Integration
- Uses OpenAI-style function tool calls
- Multi-agent architecture
- Planning phase before execution for Game Constructor tasks
- Streaming responses with interruption support

### State Management
- Track all character states (player, companions, NPCs, enemies)
- Maintain attribute values across all entities
- Real-time updates to UI based on agent actions
- Game state saved as JSON "save file" to disk
- Assets stored server-side with identifiers for save/load

## Project Structure

```
DnD_with_robots/
├── backend/
│   ├── main.py                 # FastAPI app entry point
│   ├── requirements.txt
│   ├── config.py              # OpenRouter API config, env vars
│   ├── models/
│   │   ├── character.py       # Character state models
│   │   ├── item.py           # Item models
│   │   ├── monster.py        # Monster models
│   │   ├── game_state.py     # Game state models
│   │   └── message.py        # Message models
│   ├── agents/
│   │   ├── game_constructor.py  # GC agent logic
│   │   ├── dm.py               # DM agent logic
│   │   ├── npc.py              # NPC/Companion agent logic
│   │   └── agent_utils.py      # Shared agent utilities
│   ├── tools/
│   │   ├── dm_tools.py         # DM function tool implementations
│   │   ├── npc_tools.py        # NPC/Companion tool implementations
│   │   └── gc_tools.py         # Game Constructor tool implementations
│   ├── services/
│   │   ├── openrouter_client.py  # OpenRouter API client
│   │   ├── image_generator.py    # Image generation service
│   │   ├── game_manager.py       # Game state management
│   │   └── context_builder.py    # Agent context building
│   ├── websocket/
│   │   ├── connection_manager.py
│   │   └── handlers.py
│   └── storage/
│       ├── saves/             # Game save files
│       ├── assets/            # Generated images
│       └── memories/          # NPC memory files
├── frontend/
│   ├── package.json
│   ├── vite.config.js
│   ├── index.html
│   ├── src/
│   │   ├── main.jsx          # App entry point
│   │   ├── App.jsx           # Main app component
│   │   ├── store/
│   │   │   └── gameStore.js  # Zustand store
│   │   ├── components/
│   │   │   ├── SetupForm.jsx
│   │   │   ├── GameBoard.jsx
│   │   │   ├── ChatBox.jsx
│   │   │   ├── CharacterCard.jsx
│   │   │   ├── InventoryPanel.jsx
│   │   │   ├── DynamicControls.jsx
│   │   │   ├── AgentStatus.jsx
│   │   │   └── MessageRouting.jsx
│   │   ├── services/
│   │   │   └── websocket.js
│   │   └── styles/
│   │       └── main.css
│   └── public/
│       └── assets/
├── .env.example
├── .gitignore
├── README.md
└── GAME_SPEC.md
```

## Implementation Order

### Phase 1: Foundation (MVP Core)
1. **Backend Setup**
   - FastAPI app with basic structure
   - OpenRouter client integration
   - WebSocket connection manager
   - Basic data models (Character, Item, Message)

2. **Frontend Setup**
   - React app with Vite
   - Zustand store setup
   - WebSocket client
   - Basic UI layout (setup form, chat box, game board)

3. **Basic Communication**
   - WebSocket bidirectional communication
   - Message sending/receiving
   - Simple chat display

### Phase 2: Game Constructor
1. **GC Agent Implementation**
   - Agent loop with planning phase
   - All 7 creation tasks (Story, NPCs, Monsters, Locations, Assets, Controls, Items)
   - Function tool call handling
   - Image generation for avatars and assets
   - Save initial game state to JSON

2. **GC UI Integration**
   - Setup form submission
   - Agent status display during GC work
   - Progress indication through GC's 7 tasks
   - Transition to game view when complete

### Phase 3: DM & Turn System
1. **DM Agent Implementation**
   - DM agent with full context (40-turn sliding window)
   - All DM tools (spawn, move, update, dice, whisper, etc.)
   - Automatic dice rolling (3-7 turns)
   - Board state summary generation

2. **Turn Management**
   - Player turn control (end turn button)
   - Turn order enforcement
   - Response streaming with interruption
   - Item/control attachment to messages

3. **DM UI Integration**
   - DM avatar and chat display
   - Board state visualization
   - Character positions and effects display
   - Dynamic controls rendering

### Phase 4: NPCs & Companions
1. **NPC/Companion Agent Implementation**
   - Agent loop with context management
   - Memory tools (remember/recall)
   - Consider ending conversation tool
   - Response decision logic ("no" or response)

2. **NPC UI Integration**
   - Companion card display
   - NPC spawning visualization
   - Avatar display
   - Character state display (public attributes only)

### Phase 5: Inventory & Attributes
1. **Inventory System**
   - Inventory UI panel
   - Item display with icons
   - Drag-and-drop item attachment
   - DM item management

2. **Attribute Display**
   - Health/mana bars
   - Custom attribute display
   - Public/private attribute handling
   - Real-time updates

### Phase 6: Polish & Features
1. **Message Routing**
   - Target selection UI
   - Whisper functionality
   - Group messaging
   - Message visibility handling

2. **Save/Load**
   - Auto-save every N turns
   - Manual save button
   - Load game from save file
   - Asset loading from identifiers

3. **Image Generation Polish**
   - All missing image generation
   - Fallback icons
   - Loading states
   - Caching

### Phase 7: Testing & Refinement
1. Full game flow testing
2. Edge case handling
3. Error recovery
4. Performance optimization

## Success Criteria (Ralph Completion Promise)

The implementation is complete when:
1. ✅ Player can submit setup form and GC completes all 7 tasks
2. ✅ DM can control full game state through tools
3. ✅ Player can chat with DM and receive responses
4. ✅ Player can recruit and chat with NPCs/companions
5. ✅ Turn system works (player turn → DM turn)
6. ✅ Inventory system functional (add/remove items)
7. ✅ Response streaming with interruption works
8. ✅ Game state saves to JSON file
9. ✅ All agent context windows implemented correctly (40-turn sliding window)
10. ✅ Dynamic controls created and functional

**Ralph Completion Promise**: `<promise>AI RPG MVP COMPLETE</promise>`

## Implementation Notes & Reminders

### OpenRouter Integration
- API key stored in `.env` file (user will provide)
- Use `grok-4.1-fast` model for all agents
- Use quick summary model for agent status indicators (suggest `grok-4.1-fast` or lighter)
- Image generation through OpenRouter models

### Context Management Critical Details
- **40-turn sliding window** for DM, NPCs, and companions
- DM sees ALL messages (even whispers not directed to it)
- NPCs see only messages directed to them + public messages
- Cut-off during streaming: preserve cut-off point in context

### Agent Behavior
- **Game Constructor**: Planning phase before each of 7 tasks
- **DM**: Auto dice roll counter increments each turn, triggers at random 3-7
- **NPCs**: "Consider ending conversation" tool triggers special prompt on next turn

### UI/UX Requirements
- Real-time agent status (4-7 word summaries, auto-updating)
- Streaming responses visible in chat
- Item attachment to messages via drag-drop or click
- End turn button prominently displayed
- Dynamic controls (5 created by GC) in dedicated area

### Save File Management
- Auto-save periodically
- JSON format with all game state
- Assets stored separately with IDs
- Memory files per NPC in `storage/memories/`

### Error Handling Considerations
- Agent failures during GC setup
- WebSocket disconnections
- Invalid tool calls
- Missing images (fallback icons)
- OpenRouter rate limits

### Testing Checklist
- [ ] Full game flow from setup → play → save
- [ ] GC completes all 7 tasks with planning
- [ ] DM tools all functional
- [ ] NPC conversation and memory system
- [ ] Message routing (whisper, group, broadcast)
- [ ] Inventory management
- [ ] Turn system and interruption
- [ ] 40-turn sliding window verification
- [ ] Agent status indicators
- [ ] Dynamic controls functional

### UI Components
- Initial setup form
- Main game interface
  - DM chatbox and avatar
  - Companion spaces
  - Map/visual display area
  - Player state display
  - Message routing controls
  - Dynamic controls area (5 game-specific controls created by GC)
  - AI agent status indicators

### AI Agent Status Indicators
- Real-time status display for all active AI agents
- Shows what each agent is currently doing
- Automatic updates whenever waiting on an agent
- Uses quick summary model to generate 4-7 word descriptions
- Examples: "Creating monster encounter", "Planning story arc", "Generating NPC dialogue"

### Image Generation
- DM avatar generated by Game Constructor (OpenRouter model)
- Companion avatars generated by Game Constructor (OpenRouter model)
- Map overworld icons generated as needed (OpenRouter model)
- Images stored server-side with identifiers in save file

## Data Schemas

### Character State
```json
{
  "id": "char_001",
  "name": "Eldrin the Brave",
  "type": "player" | "companion" | "npc" | "enemy",
  "avatar_url": "/assets/avatars/eldrin.png",
  "attributes": {
    "health": {
      "current": 85,
      "max": 100,
      "type": "standard"
    },
    "money": {
      "current": 250,
      "type": "standard"
    },
    "mana": {
      "current": 60,
      "max": 80,
      "type": "custom",
      "visibility": "public" | "private"
    }
  },
  "inventory": [
    {
      "item_id": "item_042",
      "quantity": 1
    }
  ],
  "position": {
    "x": 5,
    "y": 12
  },
  "active_effects": [
    {
      "effect_id": "buff_strength",
      "name": "Strength Boost",
      "duration_turns": 3
    }
  ],
  "memory_file": "memories/char_001.txt",
  "system_prompt": "You are Eldrin, a brave warrior...",
  "private_dm_message": "Secret: You suspect the innkeeper is hiding something"
}
```

### Item Format
```json
{
  "id": "item_042",
  "name": "Healing Potion",
  "description": "Restores 30 HP when consumed",
  "properties": {
    "effect": "heal",
    "value": 30,
    "consumable": true
  },
  "rarity": "common" | "uncommon" | "rare" | "legendary",
  "sell_value": 50,
  "icon_url": "/assets/items/potion_heal.png"
}
```

### Monster Format
```json
{
  "id": "monster_007",
  "name": "Goblin Scout",
  "description": "A small, cunning creature with a penchant for ambushes",
  "attributes": {
    "health": {
      "current": 40,
      "max": 40
    }
  },
  "behavior": "aggressive" | "defensive" | "neutral",
  "loot_table": ["item_001", "item_015"],
  "icon_url": "/assets/monsters/goblin.png",
  "combat_stats": {
    "attack": 8,
    "defense": 3,
    "speed": 12
  }
}
```

### Message Format
```json
{
  "id": "msg_12345",
  "timestamp": "2026-01-24T10:30:00Z",
  "sender": {
    "id": "char_001",
    "name": "Eldrin",
    "type": "player"
  },
  "recipients": [
    {
      "id": "dm",
      "type": "dm"
    },
    {
      "id": "char_002",
      "type": "companion"
    }
  ],
  "content": "I'd like to search the room for hidden doors",
  "attachments": [
    {
      "type": "item",
      "item_id": "item_042",
      "action": "use"
    },
    {
      "type": "ui_control",
      "control_id": "magic_intensity",
      "value": 75
    }
  ],
  "visibility": "public" | "whisper",
  "interrupted_at": null | 123
}
```

### Game State (Save File)
```json
{
  "version": "1.0",
  "game_id": "game_abc123",
  "created_at": "2026-01-24T10:00:00Z",
  "last_saved": "2026-01-24T10:30:00Z",
  "config": {
    "adventure_length_minutes": 20,
    "party_size": 3,
    "theme": "Dark Fantasy",
    "player_background": "Former knight seeking redemption"
  },
  "story": {
    "narrative_arc": "...",
    "current_scene": "The Abandoned Temple",
    "quest_objectives": ["Find the artifact", "Defeat the guardian"]
  },
  "characters": {
    "char_001": { /* Character State */ },
    "char_002": { /* Character State */ }
  },
  "codex": {
    "items": [ /* 50 Item objects */ ],
    "monsters": [ /* 10 Monster objects */ ]
  },
  "map": {
    "current_location": "temple_entrance",
    "background_url": "/assets/maps/temple.png",
    "locations": [
      {
        "id": "temple_entrance",
        "name": "Temple Entrance",
        "description": "...",
        "background_url": "/assets/maps/temple.png"
      }
    ]
  },
  "assets": [
    {
      "id": "asset_001",
      "type": "prop",
      "name": "Treasure Chest",
      "position": {"x": 10, "y": 15},
      "icon_url": "/assets/props/chest.png"
    }
  ],
  "dynamic_controls": [
    {
      "id": "control_001",
      "type": "slider",
      "label": "Magic Intensity",
      "min": 0,
      "max": 100,
      "current": 50,
      "description": "Controls the ambient magical energy"
    }
  ],
  "message_history": [ /* Last 40 Message objects */ ],
  "turn_count": 15,
  "dm_state": {
    "avatar_url": "/assets/dm_avatar.png",
    "last_board_update": "2026-01-24T10:29:00Z",
    "dice_auto_roll_counter": 2
  }
}
```

### Dynamic Control Schema
```json
{
  "id": "control_001",
  "type": "slider" | "button" | "switch" | "radio",
  "label": "Magic Intensity",
  "description": "Controls the ambient magical energy in the area",
  "config": {
    "min": 0,
    "max": 100,
    "step": 5,
    "current": 50
  } | {
    "options": ["Option A", "Option B", "Option C"],
    "selected": "Option A"
  }
}
```
