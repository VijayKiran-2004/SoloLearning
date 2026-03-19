from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1 import auth, status, quests, oracle

app = FastAPI(title="System OS API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    # For explicit origins in prod: ["http://localhost:3000"]
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/v1/auth", tags=["Auth"])
app.include_router(status.router, prefix="/api/v1/status", tags=["Status"])
app.include_router(quests.router, prefix="/api/v1/quests", tags=["Quests"])
app.include_router(oracle.router, prefix="/api/v1/oracle", tags=["Oracle"])


@app.get("/")
def read_root():
    return {"message": "System OS Core Online."}
