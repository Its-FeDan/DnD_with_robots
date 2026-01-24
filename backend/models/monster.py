from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Literal
from enum import Enum
from .character import Attribute


class MonsterBehavior(str, Enum):
    AGGRESSIVE = "aggressive"
    DEFENSIVE = "defensive"
    NEUTRAL = "neutral"


class CombatStats(BaseModel):
    attack: int = 0
    defense: int = 0
    speed: int = 0


class Monster(BaseModel):
    id: str
    name: str
    description: str
    attributes: Dict[str, Attribute] = Field(default_factory=dict)
    behavior: MonsterBehavior = MonsterBehavior.NEUTRAL
    loot_table: List[str] = Field(default_factory=list)
    icon_url: Optional[str] = None
    combat_stats: CombatStats = Field(default_factory=CombatStats)
