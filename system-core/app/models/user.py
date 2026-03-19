from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime


class UserBase(SQLModel):
    username: str = Field(index=True, unique=True)
    hashed_password: str
    email: Optional[str] = Field(default=None, index=True, unique=True)
    is_active: bool = Field(default=True)

    # Game Stats
    level: int = Field(default=1)
    rank: str = Field(default="F")
    hp_current: int = Field(default=100)
    hp_max: int = Field(default=100)
    mp_current: int = Field(default=20)
    mp_max: int = Field(default=20)
    fatigue: int = Field(default=0)
    exp_current: int = Field(default=0)
    exp_next: int = Field(default=100)

    # Detailed Stats
    stat_strength: int = Field(default=10)
    stat_vitality: int = Field(default=10)
    stat_agility: int = Field(default=10)
    stat_intelligence: int = Field(default=10)
    stat_sense: int = Field(default=10)

    job: str = Field(default="NONE")
    title: str = Field(default="NONE")


class User(UserBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationship with quests (we will define Quest model next)
    # quests: List["Quest"] = Relationship(back_populates="user")
