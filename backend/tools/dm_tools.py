"""DM function tools"""

DM_TOOLS = [
    {
        "type": "function",
        "function": {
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
                        },
                        "required": ["x", "y"]
                    },
                    "custom_name": {"type": "string", "description": "Optional custom name"}
                },
                "required": ["monster_id", "position"]
            }
        }
    },
    {
        "type": "function",
        "function": {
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
                        },
                        "required": ["x", "y"]
                    }
                },
                "required": ["character_id", "position"]
            }
        }
    },
    {
        "type": "function",
        "function": {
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
                        },
                        "required": ["x", "y"]
                    },
                    "icon_description": {"type": "string", "description": "Description for icon generation"}
                },
                "required": ["asset_type", "name", "position"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "spawn_npc",
            "description": "Create and spawn a new NPC dynamically",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "description": {"type": "string"},
                    "system_prompt": {"type": "string"},
                    "initial_attributes": {"type": "object"},
                    "position": {
                        "type": "object",
                        "properties": {
                            "x": {"type": "number"},
                            "y": {"type": "number"}
                        }
                    },
                    "avatar_description": {"type": "string"}
                },
                "required": ["name", "system_prompt", "position"]
            }
        }
    },
    {
        "type": "function",
        "function": {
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
    },
    {
        "type": "function",
        "function": {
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
    },
    {
        "type": "function",
        "function": {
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
    },
    {
        "type": "function",
        "function": {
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
    },
    {
        "type": "function",
        "function": {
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
    },
    {
        "type": "function",
        "function": {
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
    },
    {
        "type": "function",
        "function": {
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
    }
]
