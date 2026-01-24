from pydantic import BaseModel, Field
from typing import Optional, Literal, List, Dict, Any
from enum import Enum


class AttributeType(str, Enum):
    STANDARD = "standard"
    CUSTOM = "custom"


class AttributeVisibility(str, Enum):
    PUBLIC = "public"
    PRIVATE = "private"


class Attribute(BaseModel):
    current: float
    max: Optional[float] = None
    type: AttributeType = AttributeType.STANDARD
    visibility: AttributeVisibility = AttributeVisibility.PUBLIC


class InventoryItem(BaseModel):
    item_id: str
    quantity: int = 1


class ActiveEffect(BaseModel):
    effect_id: str
    name: str
    duration_turns: int
    effect_description: Optional[str] = None


class Position(BaseModel):
    x: float
    y: float


class CharacterType(str, Enum):
    PLAYER = "player"
    COMPANION = "companion"
    NPC = "npc"
    ENEMY = "enemy"


class Character(BaseModel):
    id: str
    name: str
    type: CharacterType
    avatar_url: Optional[str] = None
    attributes: Dict[str, Attribute] = Field(default_factory=dict)
    inventory: List[InventoryItem] = Field(default_factory=list)
    position: Optional[Position] = None
    active_effects: List[ActiveEffect] = Field(default_factory=list)
    memory_file: Optional[str] = None
    system_prompt: Optional[str] = None
    private_dm_message: Optional[str] = None

    # Agent state
    considering_ending: bool = False
    last_response_time: Optional[str] = None
