from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, Literal
from enum import Enum


class ItemRarity(str, Enum):
    COMMON = "common"
    UNCOMMON = "uncommon"
    RARE = "rare"
    LEGENDARY = "legendary"


class Item(BaseModel):
    id: str
    name: str
    description: str
    properties: Dict[str, Any] = Field(default_factory=dict)
    rarity: ItemRarity = ItemRarity.COMMON
    sell_value: int = 0
    icon_url: Optional[str] = None
