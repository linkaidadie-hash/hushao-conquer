#!/usr/bin/env python3
"""生成游戏角色和场景SVG占位图"""
import os

# 角色数据
CHARACTERS = [
    {"id": "lin_kai", "name": "林开", "rarity": "SSR", "faction": "yangzhou", "emoji": "🔥"},
    {"id": "hong_gong", "name": "红共", "rarity": "SSR", "faction": "yangzhou", "emoji": "👓"},
    {"id": "lin_lord", "name": "林盟主", "rarity": "SSR", "faction": "yangzhou", "emoji": "👑"},
    {"id": "cao_prime", "name": "曹丞相", "rarity": "SSR", "faction": "yangzhou", "emoji": "🧠"},
    {"id": "qing_jun", "name": "情军", "rarity": "SSR", "faction": "yangzhou", "emoji": "🗡️"},
    {"id": "hua_luo", "name": "花落", "rarity": "SR", "faction": "yangzhou", "emoji": "🌸"},
    {"id": "shen_ji", "name": "神鸡", "rarity": "SR", "faction": "yangzhou", "emoji": "🐔"},
    {"id": "feng_zi", "name": "疯子", "rarity": "SR", "faction": "yangzhou", "emoji": "💢"},
    {"id": "b_lin", "name": "B林", "rarity": "SR", "faction": "yangzhou", "emoji": "🏃"},
    {"id": "xiao_luo_ke", "name": "小洛克", "rarity": "R", "faction": "yangzhou", "emoji": "❓"},
    {"id": "zhan_fengyun", "name": "战风云", "rarity": "SR", "faction": "zhan", "emoji": "🍖"},
    {"id": "zhan_feifei", "name": "战菲菲", "rarity": "SR", "faction": "zhan", "emoji": "📱"},
    {"id": "fanzhuo_hufa", "name": "饭桌护法", "rarity": "R", "faction": "zhan", "emoji": "🛡️"},
    {"id": "zhan_accountant", "name": "战氏账房", "rarity": "R", "faction": "zhan", "emoji": "🧮"},
    {"id": "tianji_hanjiangxue", "name": "寒江雪", "rarity": "SR", "faction": "tianji", "emoji": "🍢"},
    {"id": "tianji_qing", "name": "天玑晴", "rarity": "SSR", "faction": "tianji", "emoji": "👁️"},
    {"id": "tianji_xi", "name": "天玑息", "rarity": "R", "faction": "tianji", "emoji": "😵"},
    {"id": "tianji_huoren", "name": "天玑拱火人", "rarity": "R", "faction": "tianji", "emoji": "🔥"},
    {"id": "beifa", "name": "北伐", "rarity": "SSR", "faction": "beifa", "emoji": "⚔️"},
    {"id": "captain", "name": "船长", "rarity": "SR", "faction": "beifa", "emoji": "🚢"},
    {"id": "nan_guimi", "name": "男闺蜜", "rarity": "SR", "faction": "beifa", "emoji": "🎤"},
    {"id": "beifa_advisor", "name": "北伐军师", "rarity": "R", "faction": "beifa", "emoji": "📊"},
    {"id": "jiuge_pishen", "name": "九歌皮神", "rarity": "SSR", "faction": "jiuge", "emoji": "📜"},
    {"id": "jiuge_xiaoshuai", "name": "九歌小帅", "rarity": "SR", "faction": "jiuge", "emoji": "🙈"},
    {"id": "jiuge_feng_lixi", "name": "风里希", "rarity": "SSR", "faction": "jiuge", "emoji": "🏛️"},
    {"id": "jiuge_ziyuan", "name": "九歌资源官", "rarity": "R", "faction": "jiuge", "emoji": "💰"},
    {"id": "jiuge_wenshu", "name": "九歌文书", "rarity": "R", "faction": "jiuge", "emoji": "📋"},
]

# 场景数据
SCENES = [
    {"id": "group_chat", "name": "群聊大厅", "emoji": "💬"},
    {"id": "shaokao", "name": "烧烤摊", "emoji": "🍖"},
    {"id": "yangzhou_mengpin", "name": "扬州盟频", "emoji": "🎌"},
    {"id": "fanzhuo", "name": "饭桌现场", "emoji": "🍽️"},
    {"id": "zhoufu", "name": "州府大厅", "emoji": "🏛️"},
    {"id": "jiuge_meeting", "name": "九歌会议厅", "emoji": "📢"},
    {"id": "beifa_front", "name": "北伐战场", "emoji": "⚔️"},
    {"id": "tianji_street", "name": "天玑街头", "emoji": "🌃"},
]

# 稀有度颜色
RARITY_COLORS = {
    "N": "#95a5a6",
    "R": "#3498db",
    "SR": "#9b59b6",
    "SSR": "#f39c12",
}

# 阵营颜色
FACTION_COLORS = {
    "yangzhou": "#3498db",
    "zhan": "#e67e22",
    "tianji": "#9b59b6",
    "beifa": "#e74c3c",
    "jiuge": "#2c3e50",
}


def generate_char_svg(char):
    """生成角色SVG"""
    rarity_color = RARITY_COLORS.get(char["rarity"], "#95a5a6")
    faction_color = FACTION_COLORS.get(char["faction"], "#95a5a6")
    
    svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="200" height="280" viewBox="0 0 200 280">
  <defs>
    <linearGradient id="bg_{char["id"]}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:{rarity_color};stop-opacity:0.4"/>
      <stop offset="100%" style="stop-color:{faction_color};stop-opacity:0.4"/>
    </linearGradient>
    <filter id="glow_{char["id"]}">
      <feGaussianBlur stdDeviation="3" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
  </defs>
  
  <!-- 卡片背景 -->
  <rect width="200" height="280" rx="15" fill="url(#bg_{char["id"]})" stroke="{rarity_color}" stroke-width="3"/>
  
  <!-- 装饰线 -->
  <rect x="10" y="10" width="180" height="260" rx="10" fill="none" stroke="white" stroke-opacity="0.1" stroke-width="1"/>
  
  <!-- 头像区域 -->
  <circle cx="100" cy="90" r="60" fill="{rarity_color}" opacity="0.8"/>
  
  <!-- Emoji大头像 -->
  <text x="100" y="110" font-size="60" text-anchor="middle" font-weight="bold">{char["emoji"]}</text>
  
  <!-- 名字 -->
  <text x="100" y="180" font-size="22" font-weight="bold" fill="white" text-anchor="middle" filter="url(#glow_{char["id"]})">{char["name"]}</text>
  
  <!-- 稀有度 -->
  <text x="100" y="205" font-size="14" fill="{rarity_color}" text-anchor="middle" font-weight="bold">{char["rarity"]}</text>
  
  <!-- 阵营标签 -->
  <rect x="60" y="220" width="80" height="20" rx="10" fill="{faction_color}" opacity="0.8"/>
  <text x="100" y="235" font-size="10" fill="white" text-anchor="middle">{char["faction"].upper()}</text>
  
  <!-- 占位图标识 -->
  <text x="100" y="265" font-size="9" fill="#95a5a6" text-anchor="middle">动漫卡牌风格</text>
</svg>'''
    return svg


def generate_scene_svg(scene):
    """生成场景SVG"""
    svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="400" height="200" viewBox="0 0 400 200">
  <defs>
    <linearGradient id="scene_bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:#1a1a2e;stop-opacity:1"/>
      <stop offset="100%" style="stop-color:#16213e;stop-opacity:1"/>
    </linearGradient>
  </defs>
  
  <!-- 背景 -->
  <rect width="400" height="200" fill="url(#scene_bg)"/>
  
  <!-- 网格装饰 -->
  <g stroke="white" stroke-opacity="0.05" stroke-width="1">
    <line x1="0" y1="50" x2="400" y2="50"/>
    <line x1="0" y1="100" x2="400" y2="100"/>
    <line x1="0" y1="150" x2="400" y2="150"/>
    <line x1="100" y1="0" x2="100" y2="200"/>
    <line x1="200" y1="0" x2="200" y2="200"/>
    <line x1="300" y1="0" x2="300" y2="200"/>
  </g>
  
  <!-- 场景图标 -->
  <text x="200" y="80" font-size="60" text-anchor="middle" opacity="0.5">{scene["emoji"]}</text>
  
  <!-- 场景名 -->
  <text x="200" y="130" font-size="24" font-weight="bold" fill="white" text-anchor="middle">{scene["name"]}</text>
  
  <!-- 风格标签 -->
  <text x="200" y="160" font-size="12" fill="#95a5a6" text-anchor="middle">搞笑 · 抽象 · 动漫风格</text>
  
  <!-- 底部装饰 -->
  <rect x="0" y="190" width="400" height="10" fill="#3498db" opacity="0.3"/>
</svg>'''
    return svg


def generate_placeholder_svg(name="?"):
    """生成通用占位图"""
    svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="200" height="280" viewBox="0 0 200 280">
  <rect width="200" height="280" rx="15" fill="#2c3e50"/>
  <circle cx="100" cy="100" r="60" fill="#34495e"/>
  <text x="100" y="115" font-size="60" font-weight="bold" fill="#95a5a6" text-anchor="middle">{name}</text>
  <text x="100" y="220" font-size="18" fill="white" text-anchor="middle">占位图</text>
</svg>'''
    return svg


def main():
    base_dir = "C:/Users/Administrator/hushao-conquer/frontend/public/assets/images"
    
    # 创建目录
    os.makedirs(f"{base_dir}/chars", exist_ok=True)
    os.makedirs(f"{base_dir}/scenes", exist_ok=True)
    os.makedirs(f"{base_dir}/placeholder", exist_ok=True)
    
    # 生成角色图
    print("生成角色图...")
    for char in CHARACTERS:
        svg = generate_char_svg(char)
        filepath = f"{base_dir}/chars/{char['id']}.svg"
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(svg)
        print(f"  ✓ {char['name']}")
    
    # 生成场景图
    print("\n生成场景图...")
    for scene in SCENES:
        svg = generate_scene_svg(scene)
        filepath = f"{base_dir}/scenes/{scene['id']}.svg"
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(svg)
        print(f"  ✓ {scene['name']}")
    
    # 生成占位图
    print("\n生成占位图...")
    for rarity in ["N", "R", "SR", "SSR"]:
        rarity_color = RARITY_COLORS[rarity]
        svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="200" height="280" viewBox="0 0 200 280">
  <rect width="200" height="280" rx="15" fill="#2c3e50" stroke="{rarity_color}" stroke-width="3"/>
  <text x="100" y="130" font-size="80" font-weight="bold" fill="{rarity_color}" text-anchor="middle" opacity="0.5">?</text>
  <text x="100" y="180" font-size="14" fill="white" text-anchor="middle">{rarity}级角色</text>
  <text x="100" y="220" font-size="12" fill="#95a5a6" text-anchor="middle">[等待生成]</text>
</svg>'''
        filepath = f"{base_dir}/placeholder/{rarity.lower()}.svg"
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(svg)
        print(f"  ✓ {rarity}占位图")
    
    # 生成默认占位图
    with open(f"{base_dir}/placeholder/default.svg", "w", encoding="utf-8") as f:
        f.write(generate_placeholder_svg())
    
    print("\n✅ 所有SVG图片生成完成！")
    print(f"位置: {base_dir}")


if __name__ == "__main__":
    main()