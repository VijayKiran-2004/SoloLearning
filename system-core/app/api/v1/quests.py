from fastapi import APIRouter

router = APIRouter()


@router.get("/")
def get_quests():
    return {"message": "Quests endpoint"}
