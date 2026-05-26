from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from core.config import config
import random


@dataclass
class CharacterStats:
    hp: int
    atk: int
    defense: int
    spd: int
    loy: int
    mouth: int


@dataclass
class StatusEffect:
    status_id: str
    name: str
    duration: int
    data: Dict


@dataclass
class BattleCharacter:
    uid: str
    card_id: str
    name: str
    rarity: str
    faction: str
    position: str
    level: int = 1
    star: int = 1
    max_hp: int = 0
    current_hp: int = 0
    base_atk: int = 0
    base_def: int = 0
    base_spd: int = 0
    base_loy: int = 0
    base_mouth: int = 0
    gold: int = 0
    exp: int = 0
    statuses: List[StatusEffect] = field(default_factory=list)
    skills_used: List[str] = field(default_factory=list)
    alive: bool = True
    in_battle: bool = True
    meal_tickets: int = 0
    atk_buff: float = 0
    def_buff: float = 0
    spd_buff: float = 0
    loyalty_buff: int = 0
    extra_multiplier: float = 1.0
    is_boss: bool = False

    def get_atk(self) -> int:
        return int(self.base_atk * (1 + self.atk_buff) * self.extra_multiplier)

    def get_def(self) -> int:
        return int(self.base_def * (1 + self.def_buff) * self.extra_multiplier)

    def get_spd(self) -> int:
        return int(self.base_spd * (1 + self.spd_buff))

    def get_loyalty(self) -> int:
        return max(0, min(100, self.base_loy + self.loyalty_buff))

    def get_mouth(self) -> int:
        return min(100, self.base_mouth + sum(s.data.get("mouth_modifier", 0) for s in self.statuses))

    def take_damage(self, damage: int) -> int:
        actual_dmg = max(1, int(damage * (1 - self.get_def() / 500)))
        self.current_hp = max(0, self.current_hp - actual_dmg)
        if self.current_hp <= 0:
            self.alive = False
        return actual_dmg

    def heal(self, amount: int) -> int:
        actual_heal = min(amount, self.max_hp - self.current_hp)
        self.current_hp += actual_heal
        return actual_heal

    def add_status(self, status_id: str, duration: int = 2):
        status_def = config.get_status(status_id)
        if status_def:
            existing = [s for s in self.statuses if s.status_id == status_id]
            if existing:
                existing[0].duration = max(existing[0].duration, duration)
            else:
                self.statuses.append(StatusEffect(
                    status_id=status_id,
                    name=status_def["name"],
                    duration=duration,
                    data=status_def.get("effects", {})
                ))

    def remove_status(self, status_id: str) -> bool:
        self.statuses = [s for s in self.statuses if s.status_id != status_id]
        return True

    def has_status(self, status_id: str) -> bool:
        return any(s.status_id == status_id for s in self.statuses)

    def tick_statuses(self) -> List[str]:
        expired = []
        for status in self.statuses:
            if status.duration > 0:
                status.duration -= 1
            if status.duration == 0:
                expired.append(status.status_id)
        self.statuses = [s for s in self.statuses if s.duration != 0]
        return expired


class BattleEngine:
    def __init__(self, player_team: List[Dict], enemy_team: List[Dict], stage_id: str):
        self.stage = config.get_stage(stage_id)
        self.player_characters: List[BattleCharacter] = []
        self.enemy_characters: List[BattleCharacter] = []
        self.round = 0
        self.max_round = 10
        self.battle_log: List[Dict] = []
        self.random_events: List[Dict] = []
        self.total_stolen_gold = {"player": 0, "enemy": 0}
        self.recovered_gold = {"player": 0, "enemy": 0}
        self.events = config.get_events()
        
        self._init_characters(player_team, self.player_characters, is_player=True)
        self._init_characters(enemy_team, self.enemy_characters, is_player=False)

    def _init_characters(self, team: List[Dict], target: List[BattleCharacter], is_player: bool):
        for i, char_data in enumerate(team):
            card = config.get_card(char_data["card_id"])
            if not card:
                continue
            
            stats = card["stats"]
            char = BattleCharacter(
                uid=f"{'player' if is_player else 'enemy'}_{i}_{char_data['card_id']}",
                card_id=char_data["card_id"],
                name=card["name"],
                rarity=card["rarity"],
                faction=card["faction"],
                position=char_data.get("position", card.get("position", "unknown")),
                level=char_data.get("level", 1),
                star=char_data.get("star", 1),
                max_hp=stats["hp"],
                current_hp=stats["hp"],
                base_atk=stats["atk"],
                base_def=stats["def"],
                base_spd=stats["spd"],
                base_loy=stats["loy"],
                base_mouth=stats["mouth"],
                gold=self.stage.get("initial_gold", 100) if is_player else self.stage.get("initial_gold", 100),
                is_boss=char_data.get("is_boss", False)
            )
            target.append(char)

    def run(self) -> Dict:
        while not self._check_battle_end():
            self.round += 1
            
            if self.round > self.max_round:
                self._log(f"回合超过{self.max_round}，Boss进入狂暴状态！")
                for char in self.enemy_characters:
                    if char.is_boss:
                        char.atk_buff += 0.5
                        self._log(f"{char.name} 进入狂暴，攻击力+50%！")
                break

            self._round_start()
            self._action_phase()
            self._round_end()

        result = self._generate_result()
        return result

    def _round_start(self):
        self._log(f"=== 第 {self.round} 回合开始 ===")
        
        # 回合基础收入
        for char in self.player_characters + self.enemy_characters:
            if char.alive:
                char.gold += 20
                char.tick_statuses()

        # 检查金币状态对忠诚的影响
        self._check_gold_effects()

        # 随机事件
        if random.random() < 0.15:
            self._trigger_random_event()

    def _check_gold_effects(self):
        player_gold = sum(c.gold for c in self.player_characters if c.alive)
        
        for char in self.player_characters:
            if not char.alive:
                continue
            if player_gold >= 200:
                char.loyalty_buff += 5
                self._log(f"金币充裕({player_gold})，{char.name}忠诚+5")
            elif player_gold < 0:
                char.loyalty_buff -= 15
                self._log(f"金币为负({player_gold})，{char.name}忠诚-15")
                
                if player_gold < -158 and char.name == "林开":
                    char.add_status("破防", 2)
                    self._log(f"林开金币严重亏空，进入破防状态！")

    def _trigger_random_event(self):
        available_events = self.events
        event = random.choice(available_events)
        
        self._log(f"【随机事件】{event['name']}：{event['description']}")
        self.random_events.append({
            "round": self.round,
            "event": event
        })

        # 应用事件效果
        effect = event.get("battle_effect", {})
        
        if "heal_random" in effect:
            alive_chars = [c for c in self.player_characters if c.alive]
            if alive_chars:
                target = random.choice(alive_chars)
                heal = int(target.max_hp * 0.1)
                target.heal(heal)
                self._log(f"{target.name} 抢到红包，回血{heal}")

        if "all_mouth" in effect:
            for char in self.player_characters + self.enemy_characters:
                if char.alive:
                    char.base_mouth += effect["all_mouth"]

        if "enemy_all_loyalty" in effect:
            for char in self.enemy_characters:
                if char.alive:
                    char.base_loy += effect["enemy_all_loyalty"]

        if "generate_meal_tickets" in effect:
            for char in self.enemy_characters:
                if char.card_id == "zhan_fengyun" and char.alive:
                    char.meal_tickets += effect["generate_meal_tickets"]
                    self._log(f"战风云获得{effect['generate_meal_tickets']}张饭票")

        if "zhan_fengyun_bonus" in effect:
            for char in self.player_characters:
                if char.card_id == "zhan_fengyun" and char.alive:
                    char.gold += effect["zhan_fengyun_bonus"]

    def _action_phase(self):
        # 按速度排序
        all_chars = [c for c in self.player_characters + self.enemy_characters if c.alive and c.in_battle]
        all_chars.sort(key=lambda x: x.get_spd(), reverse=True)

        for char in all_chars:
            if not char.alive or not char.in_battle:
                continue

            # 检查状态
            if char.has_status("信了"):
                self._log(f"{char.name} 信了，跳过行动")
                continue

            if char.has_status("摸鱼"):
                self._log(f"{char.name} 摸鱼中...")
                if random.random() < 0.3:
                    char.meal_tickets += 1
                    self._log(f"{char.name} 摸鱼获得1张饭票")
                continue

            if char.has_status("下野"):
                char.in_battle = False
                self._log(f"{char.name} 下野离场")
                continue

            # 检查忠诚对技能的影响
            skill_success_chance = self._get_skill_success_rate(char)

            # 执行普攻或技能
            self._execute_action(char, skill_success_chance)

    def _get_skill_success_rate(self, char: BattleCharacter) -> float:
        loy = char.get_loyalty()
        if loy >= 80:
            return 1.0
        elif loy >= 50:
            return 0.9
        elif loy >= 30:
            return 0.7
        else:
            return 0.5

    def _execute_action(self, char: BattleCharacter, skill_success: float):
        # 简单的AI：70%概率释放技能，30%普攻
        if random.random() < 0.7:
            self._use_skill(char, skill_success)
        else:
            self._normal_attack(char)

    def _use_skill(self, char: BattleCharacter, success_rate: float):
        # 根据角色ID选择技能
        skill_map = {
            "lin_kai": "我要当盟主",
            "hong_gong": "女友查账",
            "lin_lord": "全盟集火",
            "cao_prime": "借刀杀人",
            "qing_jun": "斩首行动",
            "hua_luo": "稳住别送",
            "shen_ji": "鸡叫冲锋",
            "feng_zi": "越打越疯",
            "b_lin": "我先下野",
            "xiao_luo_ke": "我点错了",
            "zhan_fengyun": "蹭饭大师",
            "zhan_feifei": "坐标共享",
            "fanzhuo_hufa": "占座",
            "zhan_accountant": "账目不清",
            "tianji_hanjiangxue": "烧烤158",
            "tianji_qing": "整合上位",
            "tianji_xi": "我是谁我在哪",
            "tianji_huoren": "拱火",
            "beifa": "压线推进",
            "captain": "开船冲锋",
            "nan_guimi": "语音指挥",
            "beifa_advisor": "战前部署",
            "jiuge_pishen": "联盟整合",
            "jiuge_xiaoshuai": "刚来不知道",
            "jiuge_feng_lixi": "州府号令",
            "jiuge_ziyuan": "资源调度",
            "jiuge_wenshu": "发公告"
        }

        skill_name = skill_map.get(char.card_id, "普攻")

        if random.random() > success_rate:
            self._log(f"{char.name} 技能释放失败(忠诚不足)，改为普攻")
            self._normal_attack(char)
            return

        self._log(f"{char.name} 使用【{skill_name}】")

        # 实现具体技能效果
        if char.card_id == "lin_kai":
            for c in self.player_characters:
                if c.alive:
                    c.atk_buff += 0.15
            self._log("全队攻击+15%，持续2回合")
            if char.gold < 50:
                char.add_status("复仇", 2)
                self._log("林开获得复仇状态")

        elif char.card_id == "hong_gong":
            # 清除debuff
            for c in self.player_characters:
                if c.has_status("信了"):
                    c.remove_status("信了")
                if c.has_status("破防"):
                    c.remove_status("破防")
            self._log("清除己方信了/破防状态")
            # 追回金币
            recovered = int(self.total_stolen_gold["player"] * 0.3)
            self.recovered_gold["player"] += recovered
            for c in self.player_characters:
                c.gold += recovered // len([x for x in self.player_characters if x.alive])
            self._log(f"追回{recovered}金币")

        elif char.card_id == "zhan_fengyun":
            # 蹭饭大师
            target = random.choice([c for c in self.enemy_characters if c.alive])
            if target:
                stolen = min(50, target.gold)
                target.gold -= stolen
                char.gold += stolen
                char.meal_tickets += 1
                self.total_stolen_gold["player"] += stolen
                self._log(f"偷取{target.name} {stolen}金币，获得1张饭票")
                
                heal = int(char.base_atk * 1.2)
                char.heal(heal)
                self._log(f"回复{heal}生命")

        elif char.card_id == "tianji_hanjiangxue":
            # 烧烤158
            target = random.choice([c for c in self.player_characters if c.alive])
            if target:
                stolen = min(158, target.gold)
                target.gold -= stolen
                char.gold += stolen
                self.total_stolen_gold["enemy"] += stolen
                self._log(f"偷取{target.name} {stolen}金币")
                
                if stolen < 158:
                    target.add_status("破防", 2)
                    self._log(f"{target.name} 附加破防状态")

        elif char.card_id == "qing_jun":
            # 斩首行动
            targets = [c for c in self.enemy_characters if c.alive and c.position in ["support", "healer", "mage"]]
            if not targets:
                targets = [c for c in self.enemy_characters if c.alive]
            target = targets[0] if targets else None
            
            if target:
                base_dmg = char.get_atk() * 1.8
                if target.has_status("被报点"):
                    base_dmg = char.get_atk() * 2.2
                
                dmg = target.take_damage(int(base_dmg))
                self._log(f"斩首{target.name}，造成{dmg}伤害")
                
                if not target.alive:
                    self._log(f"{target.name} 被击杀！情军追加普攻")
                    second_target = random.choice([c for c in self.enemy_characters if c.alive])
                    if second_target:
                        dmg2 = second_target.take_damage(char.get_atk())
                        self._log(f"追加攻击{dmg2}伤害")

        elif char.card_id == "zhan_feifei":
            # 坐标共享
            targets = [c for c in self.player_characters if c.alive]
            targets.sort(key=lambda x: x.get_atk(), reverse=True)
            if targets:
                target = targets[0]
                target.add_status("被报点", 2)
                target.base_loy -= 15
                self._log(f"{target.name} 被报点，受伤+25%，忠诚-15")

        elif char.card_id == "jiuge_pishen":
            # 联盟整合
            targets = [c for c in self.player_characters if c.alive and c.get_loyalty() < 40]
            if targets:
                target = targets[0]
                target.add_status("整合", 1)
                self._log(f"{target.name} 被整合，控制1回合")
            else:
                for c in self.player_characters:
                    c.base_loy -= 10
                self._log("敌方全体忠诚-10")

        else:
            self._normal_attack(char)

    def _normal_attack(self, attacker: BattleCharacter):
        targets = self.enemy_characters if attacker.uid.startswith("player") else self.player_characters
        alive_targets = [t for t in targets if t.alive]
        
        if not alive_targets:
            return

        target = random.choice(alive_targets)
        
        base_dmg = attacker.get_atk()
        if target.has_status("被报点"):
            base_dmg *= 1.25
        if attacker.has_status("复仇"):
            base_dmg *= 1.2
        if attacker.has_status("发癫") and random.random() < 0.3:
            # 发癫可能打自己人
            targets = self.player_characters if attacker.uid.startswith("player") else self.enemy_characters
            target = random.choice([t for t in targets if t.alive])
            self._log(f"{attacker.name} 发癫了，攻击目标变为{target.name}")

        # 随机浮动
        base_dmg *= random.uniform(0.9, 1.1)
        
        # 最低伤害
        base_dmg = max(int(attacker.base_atk * 0.2), int(base_dmg))
        
        # 检查克制
        if target.has_status("不粘锅"):
            other_targets = [t for t in targets if t.alive and t != target]
            if other_targets:
                target = random.choice(other_targets)
                self._log(f"{target.name} 的不粘锅生效，伤害转移")
        
        dmg = target.take_damage(int(base_dmg))
        self._log(f"{attacker.name} 攻击 {target.name}，造成 {dmg} 伤害")

    def _round_end(self):
        # 饭票效果
        for char in self.player_characters + self.enemy_characters:
            if char.alive and char.meal_tickets > 0:
                heal = int(char.max_hp * 0.05 * char.meal_tickets)
                char.heal(heal)
                char.def_buff += min(0.3, char.meal_tickets * 0.03)
                
        # 检查Boss狂暴
        for char in self.enemy_characters:
            if char.is_boss and char.alive:
                hp_percent = char.current_hp / char.max_hp
                if hp_percent < 0.5 and self.round >= 6:
                    self._log(f"Boss {char.name} 进入狂暴！")

    def _check_battle_end(self) -> bool:
        player_alive = any(c.alive for c in self.player_characters)
        enemy_alive = any(c.alive for c in self.enemy_characters)
        
        return not (player_alive and enemy_alive)

    def _generate_result(self) -> Dict:
        player_won = all(not c.alive for c in self.enemy_characters)
        
        result = {
            "victory": player_won,
            "round": self.round,
            "player_survivors": [c.name for c in self.player_characters if c.alive],
            "enemy_survivors": [c.name for c in self.enemy_characters if c.alive],
            "random_events": self.random_events,
            "total_stolen": self.total_stolen_gold,
            "total_recovered": self.recovered_gold,
            "battle_log": self.battle_log
        }
        
        # 计算战报统计
        all_chars = self.player_characters + self.enemy_characters
        result["mvp"] = self._get_mvp(all_chars, player_won)
        result["top_dps"] = self._get_top_dps(all_chars, player_won)
        result["most_stolen"] = self._get_most_stolen(all_chars)
        result["most_recovered"] = max(
            [c for c in self.player_characters if c.alive],
            key=lambda x: self.recovered_gold.get("player", 0),
            default=None
        )
        
        return result

    def _get_mvp(self, chars: List[BattleCharacter], player_won: bool) -> str:
        team = [c for c in chars if c.uid.startswith("player")] if player_won else [c for c in chars if c.uid.startswith("enemy")]
        if team:
            return max(team, key=lambda x: x.max_hp - x.current_hp).name
        return "无"

    def _get_top_dps(self, chars: List[BattleCharacter], player_won: bool) -> str:
        team = [c for c in chars if c.uid.startswith("player")] if player_won else [c for c in chars if c.uid.startswith("enemy")]
        if team:
            return max(team, key=lambda x: x.get_atk()).name
        return "无"

    def _get_most_stolen(self, chars: List[BattleCharacter]) -> str:
        if self.total_stolen_gold["enemy"] > self.total_stolen_gold["player"]:
            return "寒江雪"
        return "战风云"

    def _log(self, message: str):
        self.battle_log.append({
            "round": self.round,
            "message": message
        })