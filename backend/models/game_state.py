from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from .character import Character
from .item import Item
from .monster import Monster
from .message import Message


class GameConfig(BaseModel):
    adventure_length_minutes: int = 20
    party_size: Optional[int] = None
    theme: Optional[str] = None
    player_background: Optional[str] = None


class Story(BaseModel):
    narrative_arc: str = ""
    current_scene: str = ""
    quest_objectives: List[str] = Field(default_factory=list)
    story_beats: List[str] = Field(default_factory=list)


class Location(BaseModel):
    id: str
    name: str
    description: str
    background_url: Optional[str] = None


class MapState(BaseModel):
    current_location: str = ""
    background_url: Optional[str] = None
    locations: List[Location] = Field(default_factory=list)


class Asset(BaseModel):
    id: str
    type: str
    name: str
    position: Dict[str, float]
    icon_url: Optional[str] = None


class DynamicControl(BaseModel):
    id: str
    type: str  # slider, button, switch, radio
    label: str
    description: Optional[str] = None
    config: Dict[str, Any] = Field(default_factory=dict)


class Codex(BaseModel):
    items: List[Item] = Field(default_factory=list)
    monsters: List[Monster] = Field(default_factory=list)


class DMState(BaseModel):
    avatar_url: Optional[str] = None
    last_board_update: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    dice_auto_roll_counter: int = 0


class GameState(BaseModel):
    version: str = "1.0"
    game_id: str
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    last_saved: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    config: GameConfig
    story: Story = Field(default_factory=Story)
    characters: Dict[str, Character] = Field(default_factory=dict)
    codex: Codex = Field(default_factory=Codex)
    map: MapState = Field(default_factory=MapState)
    assets: List[Asset] = Field(default_factory=list)
    dynamic_controls: List[DynamicControl] = Field(default_factory=list)
    message_history: List[Message] = Field(default_factory=list)
    turn_count: int = 0
    dm_state: DMState = Field(default_factory=DMState)

    # Runtime state (not saved)
    gc_setup_complete: bool = False
    game_started: bool = False
