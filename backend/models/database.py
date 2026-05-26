from sqlalchemy import create_engine, Column, Integer, String, JSON, DateTime, Boolean, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os

DATABASE_PATH = os.path.join(os.path.dirname(__file__), "..", "hushao.db")
engine = create_engine(f"sqlite:///{DATABASE_PATH}", echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    nickname = Column(String, unique=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    gold = Column(Integer, default=1000)
    daily_gold_claimed = Column(DateTime, nullable=True)
    daily_free_gacha_claimed = Column(DateTime, nullable=True)
    total_gacha_count = Column(Integer, default=0)
    total_ssr_count = Column(Integer, default=0)


class UserCard(Base):
    __tablename__ = "user_cards"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True)
    card_id = Column(String, index=True)
    level = Column(Integer, default=1)
    star = Column(Integer, default=1)
    exp = Column(Integer, default=0)
    obtained_at = Column(DateTime, default=datetime.utcnow)
    is_duplicate = Column(Boolean, default=False)


class Team(Base):
    __tablename__ = "teams"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True)
    slot_1 = Column(String, nullable=True)
    slot_2 = Column(String, nullable=True)
    slot_3 = Column(String, nullable=True)
    slot_4 = Column(String, nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow)


class BattleLog(Base):
    __tablename__ = "battle_logs"

    id = Column(Integer, primary_key=True, index=True)
    battle_id = Column(String, unique=True, index=True)
    user_id = Column(Integer, index=True)
    stage_id = Column(String)
    victory = Column(Boolean)
    player_team = Column(JSON)
    enemy_team = Column(JSON)
    battle_log = Column(JSON)
    report = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)


class GachaLog(Base):
    __tablename__ = "gacha_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True)
    pool = Column(String)
    card_id = Column(String)
    rarity = Column(String)
    is_free = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class StageProgress(Base):
    __tablename__ = "stage_progress"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True)
    stage_id = Column(String)
    cleared = Column(Boolean, default=False)
    clear_count = Column(Integer, default=0)
    first_clear_at = Column(DateTime, nullable=True)
    best_record = Column(JSON, nullable=True)


class UnlockedPool(Base):
    __tablename__ = "unlocked_pools"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True)
    pool_name = Column(String)
    unlocked_at = Column(DateTime, default=datetime.utcnow)


def init_db():
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()