import json
import os
from typing import Dict, List, Optional


class ImagePromptGenerator:
    """根据角色性格和视觉关键词自动生成AI绘图提示词"""
    
    BASE_STYLE = "anime card style, comedic, abstract, light Chinese style, group chat meme vibe, not realistic, expressive, cartoonish"
    
    FACTION_SCENES = {
        "yangzhou": {
            "background": "盟频大厅场景, 战旗飘扬, 热血集结, 混乱热闹",
            "atmosphere": "热血, 混乱, 高战集结, 扬州风格"
        },
        "zhan": {
            "background": "饭桌场景, 烧烤摊, 夜市, 聚餐包间",
            "atmosphere": "蹭饭, 摸鱼, 生活气息, 搞笑"
        },
        "tianji": {
            "background": "路边摊, 深夜群聊, 乐子现场, 混乱街道",
            "atmosphere": "抽象, 随机, 乐子人, 混乱"
        },
        "beifa": {
            "background": "正面战场, 前线营地, 语音会议室",
            "atmosphere": "强敌, 压迫感, 兄弟感, 正面"
        },
        "jiuge": {
            "background": "州府大厅, 整合会议室, 公告大厅, 资源仓库",
            "atmosphere": "政治, 压迫, 秩序感, 权谋"
        }
    }
    
    RARITY_FRAME = {
        "N": "gray card border, simple frame, plain",
        "R": "blue card border, slight glow, normal",
        "SR": "purple card border, obvious glow, purple particles",
        "SSR": "gold card border, strong glow, golden particles, shiny",
        "UR": "red-gold card border, explosive glow, legendary effect"
    }
    
    @classmethod
    def generate_character_prompt(cls, card_data: Dict) -> str:
        """根据角色数据自动生成绘图提示词"""
        
        personality = card_data.get("personality", "")
        visual_keywords = card_data.get("visual_keywords", "")
        comedy_style = card_data.get("comedy_style", "")
        faction = card_data.get("faction", "yangzhou")
        rarity = card_data.get("rarity", "R")
        name = card_data.get("name", "")
        
        # 获取阵营场景
        faction_scene = cls.FACTION_SCENES.get(faction, cls.FACTION_SCENES["yangzhou"])
        
        # 获取稀有度边框
        frame = cls.RARITY_FRAME.get(rarity, cls.RARITY_FRAME["R"])
        
        # 构建提示词
        prompt_parts = [
            f"{name}角色立绘",
            visual_keywords,
            f"性格特点: {personality}",
            f"搞笑元素: {comedy_style}",
            faction_scene["background"],
            faction_scene["atmosphere"],
            cls.BASE_STYLE,
            frame,
            "card format, character portrait, clean background, full body",
            "high quality, detailed, anime style illustration"
        ]
        
        return ", ".join(filter(None, prompt_parts))
    
    @classmethod
    def generate_skill_prompt(cls, card_data: Dict, skill_name: str) -> str:
        """生成技能特效提示词"""
        return f"skill effect animation, {skill_name}, anime style, glowing particles, {card_data.get('faction', 'yangzhou')} faction theme"
    
    @classmethod
    def generate_scene_prompt(cls, scene_type: str, faction: str = None) -> str:
        """生成场景背景提示词"""
        
        scenes = {
            "group_chat": "微信群聊界面, 手机屏幕截图风格, 群消息气泡, meme表情包",
            "shaokao": "烧烤摊, 烟火气, 路边摊, 烤串, 啤酒, 夏天夜晚",
            "yangzhou_盟频": "扬州盟频道大厅, 战旗, 地图大屏, 指挥中心, 热血",
            "fanzhuo": "饭桌, 聚餐, 菜肴丰盛, 筷子, 碗筷, 生活气息",
            "zhoufu": "州府大厅, 古风建筑, 权谋氛围, 政治感",
            "jiuge_会议": "会议室, 公告牌, 九歌标志, 政治压迫感",
            "beifa_战场": "前线战场, 军营帐篷, 战鼓, 紧张感",
            "tianji_街头": "街头, 混乱, 霓虹灯, 深夜, 抽象氛围"
        }
        
        scene = scenes.get(scene_type, scenes["group_chat"])
        
        if faction and faction in cls.FACTION_SCENES:
            faction_atmosphere = cls.FACTION_SCENES[faction]["atmosphere"]
            scene = f"{scene}, {faction_atmosphere}"
        
        return f"{scene}, {cls.BASE_STYLE}, background art, static scene"
    
    @classmethod
    def generate_event_prompt(cls, event_type: str, characters: List[str] = None) -> str:
        """生成随机事件场景提示词"""
        
        event_scenes = {
            "红包": "手机红包界面, 红包雨, 金币满天飞, 喜庆",
            "吵架": "群聊吵架, 对骂气泡, emoji表情, 混乱",
            "下野": "突然离场, 背影, 烟雾效果, 迷茫",
            "烧烤": "烧烤摊交易, 158转账界面, 笑里藏刀",
            "饭局": "蹭饭现场, 筷子飞舞, 战风云占座",
            "整合": "九歌公告, 整合通知书, 政治压迫"
        }
        
        scene = event_scenes.get(event_type, event_scenes["红包"])
        
        if characters:
            scene = f"{scene}, 包含角色: {', '.join(characters)}"
        
        return f"{scene}, {cls.BASE_STYLE}, event illustration, comedic scene"
    
    @classmethod
    def generate_thumbnail_prompt(cls, card_data: Dict) -> str:
        """生成缩略图提示词（用于列表展示）"""
        return f"{card_data.get('name', '')} thumbnail, {card_data.get('visual_keywords', '')}, {cls.BASE_STYLE}, small icon, circle frame"


class SceneBackgroundManager:
    """场景背景管理器"""
    
    SCENE_TYPES = [
        "group_chat",    # 群聊大厅
        "shaokao",       # 烧烤摊
        "yangzhou_mengpin",  # 扬州盟频
        "fanzhuo",       # 饭桌现场
        "zhoufu",        # 州府大厅
        "jiuge_meeting", # 九歌会议厅
        "beifa_front",   # 北伐战场
        "tianji_street"  # 天玑街头
    ]
    
    @classmethod
    def get_scene_for_faction(cls, faction: str, event_type: str = None) -> str:
        """根据阵营和事件类型返回适合的场景"""
        
        faction_scenes = {
            "yangzhou": ["yangzhou_mengpin", "group_chat"],
            "zhan": ["fanzhuo", "shaokao"],
            "tianji": ["tianji_street", "shaokao", "group_chat"],
            "beifa": ["beifa_front", "group_chat"],
            "jiuge": ["zhoufu", "jiuge_meeting"]
        }
        
        scenes = faction_scenes.get(faction, ["group_chat"])
        
        if event_type:
            # 根据事件类型调整场景
            event_scene_map = {
                "红包": "group_chat",
                "烧烤": "shaokao",
                "饭局": "fanzhuo",
                "整合": "jiuge_meeting",
                "吵架": "yangzhou_mengpin"
            }
            if event_type in event_scene_map:
                return event_scene_map[event_type]
        
        return scenes[0]


def get_image_url(card_id: str, image_type: str = "char") -> str:
    """获取图片URL，自动处理不存在的情况"""
    base_path = "assets/images"
    
    if image_type == "char":
        return f"{base_path}/chars/{card_id}.png"
    elif image_type == "scene":
        return f"{base_path}/scenes/{card_id}.png"
    elif image_type == "skill":
        return f"{base_path}/skills/{card_id}.png"
    else:
        return f"{base_path}/misc/{card_id}.png"


def get_placeholder_url(card_id: str = "default") -> str:
    """获取占位图URL"""
    return f"assets/images/placeholder/{card_id}.png"


def check_image_exists(relative_path: str) -> bool:
    """检查图片是否存在"""
    base_dir = os.path.join(os.path.dirname(__file__), "..", "..", "frontend", "public")
    full_path = os.path.join(base_dir, relative_path)
    return os.path.exists(full_path)