from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime


class QuestBase(SQLModel):
    type: str = Field(index=True)  # "[DAILY QUEST]" or "[MAIN QUEST]"
    title: str
    progress_text: str
    percentage: int = Field(default=0)
    is_completed: bool = Field(default=False)
    user_id: int = Field(foreign_key="user.id")


class Quest(QuestBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # user: Optional["User"] = Relationship(back_populates="quests")
