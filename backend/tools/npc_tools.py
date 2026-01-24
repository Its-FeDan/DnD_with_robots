"""NPC/Companion function tools"""

NPC_TOOLS = [
    {
        "type": "function",
        "function": {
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
    },
    {
        "type": "function",
        "function": {
            "name": "recall_memory",
            "description": "Read from persistent memory file",
            "parameters": {
                "type": "object",
                "properties": {}
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "consider_ending_conversation",
            "description": "Signal that you might want to stop responding for now",
            "parameters": {
                "type": "object",
                "properties": {
                    "reason": {"type": "string", "description": "Why you want to pause"}
                },
                "required": ["reason"]
            }
        }
    }
]
