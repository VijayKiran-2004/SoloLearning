from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlmodel import Session, select
from app.db.session import get_session
from app.models.user import User
from app.services.llm_engine import llm_service
from passlib.context import CryptContext

router = APIRouter()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class UserCreate(BaseModel):
    username: str
    password: str


class UserLogin(BaseModel):
    username: str
    password: str


@router.post("/register")
def register(user_in: UserCreate, session: Session = Depends(get_session)):
    # 1. Check if user exists
    user = session.exec(
        select(User).where(User.username == user_in.username)
    ).first()
    if user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The System already recognizes this Player.",
        )

    # 2. Create foundational user record (Pre-Awakening)
    hashed_password = pwd_context.hash(user_in.password)
    new_user = User(username=user_in.username, hashed_password=hashed_password)
    session.add(new_user)
    session.commit()
    session.refresh(new_user)

    # 3. Trigger The Awakening Prompt (LLM generated status)
    try:
        awakened_status = llm_service.generate_awakening_prompt(
            new_user.username
        )

        # 4. Save initialized stats to DB
        new_user.level = awakened_status.level
        new_user.rank = awakened_status.rank
        new_user.hp_current = awakened_status.hp[0]
        new_user.hp_max = awakened_status.hp[1]
        new_user.mp_current = awakened_status.mp[0]
        new_user.mp_max = awakened_status.mp[1]
        new_user.fatigue = awakened_status.fatigue

        new_user.stat_strength = awakened_status.stats.strength
        new_user.stat_vitality = awakened_status.stats.vitality
        new_user.stat_agility = awakened_status.stats.agility
        new_user.stat_intelligence = awakened_status.stats.intelligence
        new_user.stat_sense = awakened_status.stats.sense

        new_user.job = awakened_status.job
        new_user.title = awakened_status.title

        session.add(new_user)
        session.commit()
        session.refresh(new_user)

        return {
            "message": "Player Registered and Awakened.",
            "status": awakened_status.model_dump(),
        }
    except Exception as e:
        # Fallback if LLM fails
        return {
            "message": "Player Registered, but Awakening failed. The System is unstable.",
            "error": str(e),
        }


@router.post("/login")
def login(user_in: UserLogin, session: Session = Depends(get_session)):
    # Simple login stub
    user = session.exec(
        select(User).where(User.username == user_in.username)
    ).first()
    if not user or not pwd_context.verify(
        user_in.password, user.hashed_password
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
        )

    return {"message": "Login successful", "player_id": user.id}
