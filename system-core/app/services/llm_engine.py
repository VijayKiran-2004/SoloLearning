import json
import os
from langchain_ollama import OllamaLLM
from app.core.config import settings
from app.schemas.player_schema import PlayerStatus
from app.services.rag_pipeline import rag_service

# Load the Artificial Soul
SOUL_PATH = os.path.join(
    os.path.dirname(os.path.dirname(__file__)), "core", "SOUL.json"
)


def build_soul_text(soul_dict):
    def flatten(d, indent=0):
        lines = []
        prefix = "  " * indent
        if isinstance(d, dict):
            for k, v in d.items():
                if isinstance(v, (dict, list)):
                    lines.append(
                        f"{prefix}- {str(k).replace('_', ' ').title()}:"
                    )
                    lines.extend(flatten(v, indent + 1))
                else:
                    lines.append(
                        f"{prefix}- {str(k).replace('_', ' ').title()}: {v}"
                    )
        elif isinstance(d, list):
            for item in d:
                lines.append(f"{prefix}- {item}")
        return lines

    return "\n".join(flatten(soul_dict))


try:
    with open(SOUL_PATH, "r") as f:
        SYSTEM_SOUL = json.load(f)

        _id = build_soul_text(SYSTEM_SOUL.get("system_identity", {}))
        _tone = build_soul_text(SYSTEM_SOUL.get("temperament_and_tone", {}))
        _lex = build_soul_text(SYSTEM_SOUL.get("system_lexicon", {}))
        _dirs = build_soul_text(SYSTEM_SOUL.get("prime_directives", {}))
        _mech = build_soul_text(SYSTEM_SOUL.get("mechanics_and_mapping", {}))
        _state = build_soul_text(SYSTEM_SOUL.get("state_reactions", {}))
        _temp = build_soul_text(SYSTEM_SOUL.get("temporal_awareness", {}))
        _auto = build_soul_text(SYSTEM_SOUL.get("autonomous_triggers", {}))

        BASE_SOUL_PROMPT = f"""
        [CORE IDENTITY]
        {_id}

        [TEMPERAMENT]
        {_tone}

        [LEXICON]
        {_lex}

        [DIRECTIVES]
        {_dirs}

        [MECHANICS]
        {_mech}

        [REACTIONS]
        {_state}

        [TEMPORAL]
        {_temp}

        [TRIGGERS]
        {_auto}
        """

        _out = SYSTEM_SOUL.get("output_constraints", {})
        ORACLE_OUTPUT_PROMPT = f"""
        [OUTPUT CONSTRAINTS]
        Format: {_out.get("format", "JSON")}
        Schema Requirements: {_out.get("schema", "{{}}")}
        Respond strictly with the valid JSON matching the schema requirements.
        Do not include markdown backticks or external text like ```json.
        """
except Exception as e:
    print(f"[SYSTEM ERROR] Failed to load SOUL: {e}")
    BASE_SOUL_PROMPT = (
        "Role: You are the [SYSTEM], an omnipresent, absolute AI."
    )
    ORACLE_OUTPUT_PROMPT = "Respond as the system."


class LLMEngine:
    def __init__(self):
        self.llm = OllamaLLM(model="llama3.2", base_url=settings.OLLAMA_BASE_URL)

    def generate_awakening_prompt(self, user_name: str) -> PlayerStatus:
        prompt = f"""
        {BASE_SOUL_PROMPT}

        Objective: Initialize the Player's first status window following their "Awakening."
        Player Name: {user_name}

        [OUTPUT CONSTRAINTS]
        Respond with ONLY a valid JSON string matching exactly this:
        {{
          "level": 1,
          "rank": "F",
          "hp": [100, 100],
          "mp": [20, 20],
          "fatigue": 0,
          "stats": {{ "strength": 10, "vitality": 10, "agility": 10, "intelligence": 10, "sense": 10 }},
          "job": "NONE",
          "title": "NONE",
          "active_quests": [
            {{ "type": "[DAILY QUEST]", "title": "Physical & Mental Sync", "progress_text": "0/10 Push-ups, 0/1 Hydration Check", "percentage": 0 }}
          ],
          "system_alarm": "WELCOME, PLAYER {user_name}."
        }}
        """
        response = self.llm.invoke(prompt)

        clean_json = response.strip()
        if clean_json.startswith("```json"):
            clean_json = clean_json[7:]
        if clean_json.endswith("```"):
            clean_json = clean_json[:-3]

        data = json.loads(clean_json.strip())
        return PlayerStatus(**data)

    def generate_oracle_response(self, query: str) -> dict:
        """
        Oracle endpoint that answers coding queries backed by
        the Library of Alexandria (RAG). Returns raw parsed JSON dict.
        """
        rag_context = rag_service.retrieve_context(query)

        prompt = f"""
        {BASE_SOUL_PROMPT}

        You must answer the Player's query using ONLY the verified
        knowledge provided below. If the answer is not contained within,
        you must state: "[WARNING: THE LIBRARY HAS NO RECORDS OF THIS.]"
        Do NOT hallucinate.

        Verified Knowledge:
        {rag_context}

        Player's Query:
        {query}

        {ORACLE_OUTPUT_PROMPT}
        """
        response = self.llm.invoke(prompt)

        clean_json = response.strip()
        if clean_json.startswith("```json"):
            clean_json = clean_json[7:]
        if clean_json.endswith("```"):
            clean_json = clean_json[:-3]

        try:
            return json.loads(clean_json.strip())
        except Exception:
            # Fallback
            return {
                "action_tag": "ERROR",
                "system_dialogue": "The System's logic processor failed to parse its own data. Output corrupted.",
                "exp_change": 0,
                "hp_change": 0,
                "mp_change": 0,
                "fatigue_change": 0,
                "trigger_hidden_quest": None,
            }


llm_service = LLMEngine()
