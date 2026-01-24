from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any, Literal
from enum import Enum
from datetime import datetime


class MessageSender(BaseModel):
    id: str
    name: str
    type: str


class MessageRecipient(BaseModel):
    id: str
    type: str


class MessageAttachment(BaseModel):
    type: Literal["item", "ui_control"]
    item_id: Optional[str] = None
    control_id: Optional[str] = None
    value: Optional[Any] = None
    action: Optional[str] = None


class MessageVisibility(str, Enum):
    PUBLIC = "public"
    WHISPER = "whisper"


class Message(BaseModel):
    id: str
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    sender: MessageSender
    recipients: List[MessageRecipient] = Field(default_factory=list)
    content: str
    attachments: List[MessageAttachment] = Field(default_factory=list)
    visibility: MessageVisibility = MessageVisibility.PUBLIC
    interrupted_at: Optional[int] = None
