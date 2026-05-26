from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

from models.database import init_db
from services import game_service

app = FastAPI(title="沪少征服录 API", version="1.0.0")

# 初始化数据库
init_db()


# 请求模型
class LoginRequest(BaseModel):
    nickname: str


class DrawGachaRequest(BaseModel):
    pool: str = "normal"
    count: int = 1
    is_free: bool = False


class SaveTeamRequest(BaseModel):
    slot_1: Optional[int] = None
    slot_2: Optional[int] = None
    slot_3: Optional[int] = None
    slot_4: Optional[int] = None


class UpgradeCardRequest(BaseModel):
    card_id: int


# 响应模型
class CardResponse(BaseModel):
    id: int
    card_id: str
    name: str
    rarity: str
    faction: str
    position: str
    description: str
    level: int
    star: int
    exp: int
    stats: dict
    skills: dict
    image: str


# 路由
@app.get("/")
async def root():
    return {"message": "沪少征服录 API", "version": "1.0.0"}


@app.post("/api/login")
async def login(request: LoginRequest):
    result = game_service.create_user(request.nickname)
    return result


@app.get("/api/user/{user_id}")
async def get_user(user_id: int):
    user = game_service.get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, message="用户不存在")
    return user


@app.post("/api/user/{user_id}/claim-daily-gold")
async def claim_daily_gold(user_id: int):
    result = game_service.claim_daily_gold(user_id)
    return result


@app.post("/api/user/{user_id}/claim-daily-gacha")
async def claim_daily_free_gacha(user_id: int):
    result = game_service.claim_daily_free_gacha(user_id)
    return result


@app.post("/api/gacha/draw")
async def draw_gacha(user_id: int, request: DrawGachaRequest):
    result = game_service.draw_gacha(
        user_id=user_id,
        pool=request.pool,
        count=request.count,
        is_free=request.is_free
    )
    return result


@app.get("/api/cards/{user_id}")
async def get_cards(user_id: int):
    cards = game_service.get_user_cards(user_id)
    return {"cards": cards}


@app.get("/api/team/{user_id}")
async def get_team(user_id: int):
    team = game_service.get_team(user_id)
    return team


@app.post("/api/team/{user_id}")
async def save_team(user_id: int, request: SaveTeamRequest):
    result = game_service.save_team(
        user_id=user_id,
        slot_1=request.slot_1,
        slot_2=request.slot_2,
        slot_3=request.slot_3,
        slot_4=request.slot_4
    )
    return result


@app.post("/api/card/{user_id}/upgrade")
async def upgrade_card(user_id: int, request: UpgradeCardRequest):
    result = game_service.upgrade_card(user_id, request.card_id)
    return result


@app.get("/api/stages")
async def get_stages():
    stages = game_service.get_stages()
    return {"chapters": stages}


@app.post("/api/battle/{user_id}/start")
async def start_battle(user_id: int, stage_id: str):
    result = game_service.start_battle(user_id, stage_id)
    return result


@app.get("/api/battle/report/{battle_id}")
async def get_battle_report(battle_id: str):
    report = game_service.get_battle_report(battle_id)
    if not report:
        raise HTTPException(status_code=404, message="战报不存在")
    return report


@app.get("/api/rankings")
async def get_rankings(limit: int = 20):
    rankings = game_service.get_rankings(limit)
    return {"rankings": rankings}


@app.get("/api/pools/{user_id}")
async def get_unlocked_pools(user_id: int):
    pools = game_service.get_unlocked_pools(user_id)
    return {"unlocked_pools": pools}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)