"""Game Constructor function tools"""

GC_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "create_story",
            "description": "Create the main story arc and objectives",
            "parameters": {
                "type": "object",
                "properties": {
                    "narrative_arc": {"type": "string", "description": "Main story narrative"},
                    "quest_objectives": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of quest objectives"
                    },
                    "story_beats": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Story beats timeline"
                    }
                },
                "required": ["narrative_arc", "quest_objectives"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_npc",
            "description": "Create a recruitable NPC",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "system_prompt": {"type": "string", "description": "NPC personality and role"},
                    "initial_state": {
                        "type": "object",
                        "description": "Initial attributes and inventory"
                    },
                    "private_dm_message": {"type": "string", "description": "Secret info from DM"},
                    "avatar_description": {"type": "string", "description": "For avatar generation"}
                },
                "required": ["name", "system_prompt", "initial_state"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_monster",
            "description": "Add a monster to the codex",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "description": {"type": "string"},
                    "stats": {"type": "object", "description": "Health and combat stats"},
                    "behavior": {
                        "type": "string",
                        "enum": ["aggressive", "defensive", "neutral"]
                    },
                    "loot_table": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Item IDs"
                    },
                    "icon_description": {"type": "string"}
                },
                "required": ["name", "description", "stats"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_item",
            "description": "Add an item to the codex",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "description": {"type": "string"},
                    "properties": {"type": "object", "description": "Item effects and properties"},
                    "rarity": {
                        "type": "string",
                        "enum": ["common", "uncommon", "rare", "legendary"]
                    },
                    "sell_value": {"type": "number"}
                },
                "required": ["name", "description", "properties"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_location",
            "description": "Create a map location",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "description": {"type": "string"},
                    "background_description": {"type": "string", "description": "For image generation"}
                },
                "required": ["name", "description"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_control",
            "description": "Create a dynamic UI control",
            "parameters": {
                "type": "object",
                "properties": {
                    "type": {
                        "type": "string",
                        "enum": ["slider", "button", "switch", "radio"]
                    },
                    "label": {"type": "string"},
                    "description": {"type": "string"},
                    "config": {"type": "object", "description": "Control-specific configuration"}
                },
                "required": ["type", "label", "config"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "finalize_setup",
            "description": "Signal that game setup is complete and ready to start",
            "parameters": {
                "type": "object",
                "properties": {
                    "dm_avatar_description": {"type": "string", "description": "DM avatar description"}
                },
                "required": ["dm_avatar_description"]
            }
        }
    }
]
