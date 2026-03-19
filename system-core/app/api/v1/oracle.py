from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlmodel import Session
from app.db.session import get_session
from app.models.user import User
from app.services.llm_engine import llm_service

router = APIRouter()


class OracleQuery(BaseModel):
    player_id: int
    query: str


@router.post("/ask")
def ask_oracle(query_in: OracleQuery, session: Session = Depends(get_session)):
    user = session.get(User, query_in.player_id)
    if not user:
        raise HTTPException(status_code=404, detail="Player not found")

    # MP deduction logic
    mana_cost = 5
    if user.mp_current < mana_cost:
        raise HTTPException(
            status_code=400,
            detail="[ALARM: INSUFFICIENT MP. THE SYSTEM REFUSES TO ANSWER.]",
        )

    user.mp_current -= mana_cost
    session.add(user)
    session.commit()

    # Generate RAG-backed response (returns dict from LLM)
    llm_data = llm_service.generate_oracle_response(query_in.query)

    # Apply dynamic stat changes from SOUL
    hp_c = llm_data.get("hp_change", 0)
    mp_c = llm_data.get("mp_change", 0)
    fat_c = llm_data.get("fatigue_change", 0)
    exp_c = llm_data.get("exp_change", 0)

    user.mp_current = max(0, min(user.mp_current + mp_c, user.mp_max))
    user.hp_current = max(0, min(user.hp_current + hp_c, user.hp_max))
    user.fatigue = max(0, min(user.fatigue + fat_c, 100))
    user.exp_current += exp_c

    # Simple level up check
    while user.exp_current >= user.exp_next:
        user.exp_current -= user.exp_next
        user.level += 1
        user.exp_next = int(user.exp_next * 1.5)
        user.stat_intelligence += 1
        user.hp_max += 10
        user.hp_current = user.hp_max

    session.add(user)
    session.commit()

    # Format output for frontend response display
    tag = llm_data.get("action_tag", "SYSTEM")
    dialogue = llm_data.get("system_dialogue", "")

    output = f"[{tag}]\n{dialogue}"

    # Append stat changes to the dialogue for immediate feedback
    if exp_c != 0:
        output += f"\n[EXP {'+' if exp_c > 0 else ''}{exp_c}]"
    if hp_c != 0:
        output += f"\n[HP {'+' if hp_c > 0 else ''}{hp_c}]"
    if mp_c != 0:
        output += f"\n[MP {'+' if mp_c > 0 else ''}{mp_c}]"
    if fat_c != 0:
        output += f"\n[FATIGUE {'+' if fat_c > 0 else ''}{fat_c}]"
    if llm_data.get("trigger_hidden_quest"):
        quest = llm_data["trigger_hidden_quest"]
        output += f"\n\n*** HIDDEN QUEST UNLOCKED: {quest.get('title', 'Unknown')} ***\n{quest.get('reward_description', '')}"

    return {
        "response": output,
        "mp_remaining": getattr(user, "mp_current", 0),
        "hp_remaining": getattr(user, "hp_current", 0),
        "fatigue": getattr(user, "fatigue", 0),
        "level": getattr(user, "level", 1),
    }
