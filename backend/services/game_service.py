from datetime import datetime, timedelta
from models.database import init_db, SessionLocal, User, UserCard, Team, BattleLog, GachaLog, StageProgress, UnlockedPool
from core.config import config
import random
import uuid


def create_user(nickname: str) -> dict:
    db = SessionLocal()
    try:
        # 检查是否已存在
        existing = db.query(User).filter(User.nickname == nickname).first()
        if existing:
            return {"user_id": existing.id, "is_new": False}
        
        # 创建用户
        user = User(nickname=nickname, gold=1000)
        db.add(user)
        db.flush()
        
        # 初始赠送
        initial_cards = [
            {"card_id": "lin_kai", "rarity": "SSR"},
        ]
        
        # 随机赠送3张
        all_cards = config.get_cards()
        r_cards = [c for c in all_cards if c["rarity"] == "R"]
        sr_cards = [c for c in all_cards if c["rarity"] == "SR"]
        
        bonus_cards = random.sample(r_cards, 2)
        if sr_cards and random.random() < 0.5:
            bonus_cards.append(random.choice(sr_cards))
        else:
            bonus_cards.append(random.choice(r_cards))
        
        initial_cards.extend([{"card_id": c["id"], "rarity": c["rarity"]} for c in bonus_cards])
        
        # 添加卡牌
        for card_data in initial_cards:
            user_card = UserCard(
                user_id=user.id,
                card_id=card_data["card_id"],
                level=1,
                star=1,
                exp=0
            )
            db.add(user_card)
        
        # 创建初始队伍
        team = Team(user_id=user.id)
        db.add(team)
        
        db.commit()
        
        return {
            "user_id": user.id,
            "is_new": True,
            "initial_cards": initial_cards
        }
    finally:
        db.close()


def get_user(user_id: int) -> dict:
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return None
        
        # 检查每日奖励
        now = datetime.utcnow()
        daily_gold_available = True
        daily_free_gacha_available = True
        
        if user.daily_gold_claimed:
            if (now - user.daily_gold_claimed) < timedelta(days=1):
                daily_gold_available = False
        
        if user.daily_free_gacha_claimed:
            if (now - user.daily_free_gacha_claimed) < timedelta(days=1):
                daily_free_gacha_available = False
        
        return {
            "id": user.id,
            "nickname": user.nickname,
            "gold": user.gold,
            "daily_gold_available": daily_gold_available,
            "daily_free_gacha_available": daily_free_gacha_available,
            "total_gacha_count": user.total_gacha_count,
            "total_ssr_count": user.total_ssr_count
        }
    finally:
        db.close()


def claim_daily_gold(user_id: int) -> dict:
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return {"success": False, "message": "用户不存在"}
        
        now = datetime.utcnow()
        if user.daily_gold_claimed:
            if (now - user.daily_gold_claimed) < timedelta(days=1):
                return {"success": False, "message": "今日已领取"}
        
        user.gold += 300
        user.daily_gold_claimed = now
        db.commit()
        
        return {"success": True, "gold": user.gold, "claimed": 300}
    finally:
        db.close()


def claim_daily_free_gacha(user_id: int) -> dict:
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return {"success": False, "message": "用户不存在"}
        
        now = datetime.utcnow()
        if user.daily_free_gacha_claimed:
            if (now - user.daily_free_gacha_claimed) < timedelta(days=1):
                return {"success": False, "message": "今日已领取"}
        
        user.daily_free_gacha_claimed = now
        db.commit()
        
        return {"success": True, "free_gacha_count": 3}
    finally:
        db.close()


def draw_gacha(user_id: int, pool: str = "normal", count: int = 1, is_free: bool = False) -> dict:
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return {"success": False, "message": "用户不存在"}
        
        pool_config = config.get_pool(pool)
        if not pool_config:
            return {"success": False, "message": "卡池不存在"}
        
        cost = pool_config["cost"]["single"] if count == 1 else pool_config["cost"]["multi"]
        
        if not is_free and user.gold < cost:
            return {"success": False, "message": "金币不足"}
        
        # 保底计数
        total_count = user.total_gacha_count
        ssr_pity = pool_config["pity"]["ssr"]
        sr_pity = pool_config["pity"]["sr"]
        
        results = []
        for i in range(count):
            total_count += 1
            
            # 保底逻辑
            guaranteed_ssr = total_count >= ssr_pity
            guaranteed_sr = total_count >= sr_pity
            
            # 计算概率
            rates = pool_config["rates"].copy()
            
            if guaranteed_ssr:
                rarity = "SSR"
            elif guaranteed_sr:
                rarity = random.choices(
                    ["SSR", "SR", "R"],
                    weights=[rates["SSR"] + 10, rates["SR"] + 30, rates["R"] - 40],
                    k=1
                )[0]
                if rarity not in ["SSR", "SR"]:
                    rarity = "SR"
            else:
                roll = random.random() * 100
                if roll < rates["SSR"]:
                    rarity = "SSR"
                elif roll < rates["SSR"] + rates["SR"]:
                    rarity = "SR"
                else:
                    rarity = "R"
            
            # 获取该稀有度卡牌
            all_cards = config.get_cards()
            eligible_cards = [c for c in all_cards if c["rarity"] == rarity]
            
            # 检查保底卡池
            featured = pool_config.get("featured_cards", [])
            if featured and random.random() < 0.3:
                featured_cards = [c for c in all_cards if c["id"] in featured and c["rarity"] == rarity]
                if featured_cards:
                    eligible_cards = featured_cards
            
            if not eligible_cards:
                eligible_cards = all_cards
            
            chosen = random.choice(eligible_cards)
            
            # 检查是否已有
            existing = db.query(UserCard).filter(
                UserCard.user_id == user_id,
                UserCard.card_id == chosen["id"]
            ).first()
            
            is_duplicate = existing is not None
            
            # 添加卡牌
            card = UserCard(
                user_id=user_id,
                card_id=chosen["id"],
                level=1,
                star=1,
                exp=0,
                is_duplicate=is_duplicate
            )
            db.add(card)
            
            # 记录抽卡日志
            gacha_log = GachaLog(
                user_id=user_id,
                pool=pool,
                card_id=chosen["id"],
                rarity=rarity,
                is_free=is_free
            )
            db.add(gacha_log)
            
            results.append({
                "card_id": chosen["id"],
                "name": chosen["name"],
                "rarity": rarity,
                "faction": chosen["faction"],
                "is_duplicate": is_duplicate,
                "duplicate_to": f"{chosen['name']}黑料" if is_duplicate else None
            })
            
            if rarity == "SSR":
                user.total_ssr_count += 1
                total_count = 0
        
        # 扣除金币
        if not is_free:
            user.gold -= cost
        
        user.total_gacha_count = total_count
        db.commit()
        
        return {
            "success": True,
            "results": results,
            "gold": user.gold,
            "is_free": is_free
        }
    finally:
        db.close()


def get_user_cards(user_id: int) -> list:
    db = SessionLocal()
    try:
        cards = db.query(UserCard).filter(UserCard.user_id == user_id).all()
        
        result = []
        for card in cards:
            card_config = config.get_card(card.card_id)
            if card_config:
                result.append({
                    "id": card.id,
                    "card_id": card.card_id,
                    "name": card_config["name"],
                    "rarity": card_config["rarity"],
                    "faction": card_config["faction"],
                    "position": card_config["position"],
                    "description": card_config["description"],
                    "level": card.level,
                    "star": card.star,
                    "exp": card.exp,
                    "stats": card_config["stats"],
                    "skills": card_config["skills"],
                    "image": card_config["image"],
                    "is_duplicate": card.is_duplicate
                })
        
        return result
    finally:
        db.close()


def get_team(user_id: int) -> dict:
    db = SessionLocal()
    try:
        team = db.query(Team).filter(Team.user_id == user_id).first()
        if not team:
            return {"slots": [None, None, None, None]}
        
        slots = []
        for i in range(1, 5):
            slot = getattr(team, f"slot_{i}")
            if slot:
                card = db.query(UserCard).filter(UserCard.id == slot).first()
                if card:
                    card_config = config.get_card(card.card_id)
                    if card_config:
                        slots.append({
                            "slot": i,
                            "card_id": card.id,
                            "card_config_id": card.card_id,
                            "name": card_config["name"],
                            "rarity": card_config["rarity"],
                            "level": card.level,
                            "star": card.star
                        })
                    else:
                        slots.append({"slot": i, "card_id": slot, "name": "未知"})
                else:
                    slots.append({"slot": i, "card_id": None})
            else:
                slots.append({"slot": i, "card_id": None})
        
        return {"slots": slots}
    finally:
        db.close()


def save_team(user_id: int, slot_1: int = None, slot_2: int = None, slot_3: int = None, slot_4: int = None) -> dict:
    db = SessionLocal()
    try:
        team = db.query(Team).filter(Team.user_id == user_id).first()
        if not team:
            team = Team(user_id=user_id)
            db.add(team)
        
        team.slot_1 = slot_1
        team.slot_2 = slot_2
        team.slot_3 = slot_3
        team.slot_4 = slot_4
        team.updated_at = datetime.utcnow()
        
        db.commit()
        
        return {"success": True}
    finally:
        db.close()


def upgrade_card(user_id: int, card_id: int) -> dict:
    db = SessionLocal()
    try:
        card = db.query(UserCard).filter(
            UserCard.id == card_id,
            UserCard.user_id == user_id
        ).first()
        
        if not card:
            return {"success": False, "message": "卡牌不存在"}
        
        user = db.query(User).filter(User.id == user_id).first()
        
        # 升级消耗
        upgrade_cost = card.level * 50
        if user.gold < upgrade_cost:
            return {"success": False, "message": "金币不足"}
        
        # 升级
        card.level = min(30, card.level + 1)
        card.exp = 0
        user.gold -= upgrade_cost
        
        db.commit()
        
        # 获取新属性
        card_config = config.get_card(card.card_id)
        base_stats = card_config["stats"]
        level_mult = 1 + (card.level - 1) * 0.05
        
        return {
            "success": True,
            "new_level": card.level,
            "cost": upgrade_cost,
            "new_stats": {
                "hp": int(base_stats["hp"] * level_mult),
                "atk": int(base_stats["atk"] * level_mult),
                "def": int(base_stats["def"] * level_mult)
            }
        }
    finally:
        db.close()


def get_stages() -> list:
    chapters = config.get_stages()
    
    db = SessionLocal()
    
    result = []
    for chapter in chapters:
        chapter_data = {
            "id": chapter["id"],
            "name": chapter["name"],
            "description": chapter["description"],
            "boss": chapter["boss"],
            "stages": []
        }
        
        for stage in chapter["stages"]:
            stage_data = {
                "id": stage["id"],
                "name": stage["name"],
                "description": stage["description"],
                "is_boss": stage.get("is_boss", False),
                "rewards": stage["rewards"],
                "first_clear_reward": stage["first_clear_reward"]
            }
            chapter_data["stages"].append(stage_data)
        
        result.append(chapter_data)
    
    return result


def start_battle(user_id: int, stage_id: str) -> dict:
    db = SessionLocal()
    try:
        # 获取玩家队伍
        team = db.query(Team).filter(Team.user_id == user_id).first()
        if not team:
            return {"success": False, "message": "请先编队"}
        
        # 获取队伍卡牌
        player_cards = []
        for i in range(1, 5):
            slot = getattr(team, f"slot_{i}")
            if slot:
                card = db.query(UserCard).filter(UserCard.id == slot).first()
                if card:
                    player_cards.append({
                        "card_id": card.card_id,
                        "level": card.level,
                        "star": card.star
                    })
        
        if len(player_cards) < 1:
            return {"success": False, "message": "队伍至少需要1人"}
        
        # 获取关卡敌人
        stage = config.get_stage(stage_id)
        if not stage:
            return {"success": False, "message": "关卡不存在"}
        
        enemy_cards = stage["enemy_team"]
        
        # 执行战斗
        from core.battle import BattleEngine
        
        battle = BattleEngine(player_cards, enemy_cards, stage_id)
        result = battle.run()
        
        # 保存战斗记录
        battle_id = str(uuid.uuid4())
        battle_log = BattleLog(
            battle_id=battle_id,
            user_id=user_id,
            stage_id=stage_id,
            victory=result["victory"],
            player_team=player_cards,
            enemy_team=enemy_cards,
            battle_log=result["battle_log"],
            report=result
        )
        db.add(battle_log)
        
        # 更新关卡进度
        progress = db.query(StageProgress).filter(
            StageProgress.user_id == user_id,
            StageProgress.stage_id == stage_id
        ).first()
        
        if not progress:
            progress = StageProgress(
                user_id=user_id,
                stage_id=stage_id,
                clear_count=0
            )
            db.add(progress)
        
        progress.clear_count += 1
        if result["victory"]:
            progress.cleared = True
            if not progress.first_clear_at:
                progress.first_clear_at = datetime.utcnow()
        
        # 发放奖励
        user = db.query(User).filter(User.id == user_id).first()
        if result["victory"]:
            reward_gold = stage["rewards"]["gold"]
            if progress.clear_count == 1:  # 首通奖励
                reward_gold += stage["first_clear_reward"]
            
            user.gold += reward_gold
            result["reward_gold"] = reward_gold
            
            # 检查解锁
            if stage.get("unlock_pool"):
                unlocked = db.query(UnlockedPool).filter(
                    UnlockedPool.user_id == user_id,
                    UnlockedPool.pool_name == stage["unlock_pool"]
                ).first()
                if not unlocked:
                    unlocked = UnlockedPool(
                        user_id=user_id,
                        pool_name=stage["unlock_pool"]
                    )
                    db.add(unlocked)
                    result["unlocked_pool"] = stage["unlock_pool"]
        
        db.commit()
        
        result["battle_id"] = battle_id
        return result
    finally:
        db.close()


def get_battle_report(battle_id: str) -> dict:
    db = SessionLocal()
    try:
        log = db.query(BattleLog).filter(BattleLog.battle_id == battle_id).first()
        if not log:
            return None
        
        return {
            "battle_id": log.battle_id,
            "stage_id": log.stage_id,
            "victory": log.victory,
            "report": log.report,
            "battle_log": log.battle_log,
            "created_at": log.created_at.isoformat()
        }
    finally:
        db.close()


def get_rankings(limit: int = 20) -> list:
    db = SessionLocal()
    try:
        # 按通关数排序
        progress = db.query(
            StageProgress.user_id,
            db.func.count(StageProgress.id).label("stages_cleared")
        ).filter(
            StageProgress.cleared == True
        ).group_by(
            StageProgress.user_id
        ).order_by(
            db.func.count(StageProgress.id).desc()
        ).limit(limit).all()
        
        rankings = []
        for i, p in enumerate(progress):
            user = db.query(User).filter(User.id == p.user_id).first()
            if user:
                rankings.append({
                    "rank": i + 1,
                    "user_id": user.id,
                    "nickname": user.nickname,
                    "stages_cleared": p.stages_cleared,
                    "gold": user.gold,
                    "total_ssr": user.total_ssr_count
                })
        
        return rankings
    finally:
        db.close()


def get_unlocked_pools(user_id: int) -> list:
    db = SessionLocal()
    try:
        pools = db.query(UnlockedPool).filter(UnlockedPool.user_id == user_id).all()
        return [p.pool_name for p in pools]
    finally:
        db.close()