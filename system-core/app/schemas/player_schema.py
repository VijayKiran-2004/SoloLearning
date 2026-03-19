from pydantic import BaseModel, Field
from typing import List, Optional


class StatBlock(BaseModel):
    strength: int = Field(
        default=10, description="Algorithms and Data Structures"
    )
    vitality: int = Field(
        default=10, description="Consistency and Health Habits"
    )
    agility: int = Field(
        default=10, description="Clean Code, Syntax Accuracy, Speed"
    )
    intelligence: int = Field(
        default=10, description="System Architecture, Design Patterns"
    )
    sense: int = Field(default=10, description="Debugging, Unit Testing, QA")


class Quest(BaseModel):
    type: str = Field(description="[DAILY QUEST] or [MAIN QUEST]")
    title: str
    progress_text: str
    percentage: int


class PlayerStatus(BaseModel):
    level: int = 1
    rank: str = "F"
    hp: List[int] = Field(default=[100, 100], description="[current, max]")
    mp: List[int] = Field(default=[20, 20], description="[current, max]")
    fatigue: int = 0
    stats: StatBlock
    job: str = "NONE"
    title: str = "NONE"
    active_quests: List[Quest] = []
    system_alarm: Optional[str] = None
