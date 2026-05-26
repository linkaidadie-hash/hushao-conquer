# 沪少征服录

一款基于群友真实率土经历改编的搞笑剧情卡牌闯关游戏。

## 快速启动

### Windows
双击运行 `start.bat`

### Mac/Linux
```bash
chmod +x start.sh
./start.sh
```

## 技术栈

- 前端: Vue 3 + Vite
- 后端: Python FastAPI
- 数据库: SQLite

## 核心功能

- 🎴 **抽卡系统**: 普通抽卡、剧情卡池、保底机制
- ⚔️ **自动战斗**: 4v4回合制战斗，技能释放
- 📜 **战报系统**: 搞笑战报生成，名场面记录
- 🎭 **随机事件**: 群聊事件、角色互动、战场效果
- 😂 **搞笑剧情**: 小剧场系统，角色对话

## 项目结构

```
hushao-conquer/
├── backend/
│   ├── data/          # 配置文件
│   │   ├── cards.json      # 角色卡牌
│   │   ├── skills.json      # 技能配置
│   │   ├── statuses.json    # 状态效果
│   │   ├── stages.json     # 关卡配置
│   │   ├── events.json     # 随机事件
│   │   ├── mini_dramas.json # 小剧场
│   │   └── gacha_pools.json # 卡池配置
│   ├── core/          # 核心逻辑
│   │   ├── config.py   # 配置加载
│   │   └── battle.py  # 战斗引擎
│   ├── models/        # 数据模型
│   │   └── database.py
│   ├── routers/       # API路由
│   ├── services/      # 业务服务
│   │   └── game_service.py
│   ├── main.py        # 入口文件
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── views/     # 页面组件
│   │   ├── components/# 通用组件
│   │   ├── stores/    # 状态管理
│   │   └── router/    # 路由配置
│   ├── index.html
│   └── package.json
├── index.html         # 启动器页面
├── start.bat          # Windows启动脚本
└── start.sh           # Mac/Linux启动脚本
```

## 开发说明

### 后端
```bash
cd backend
pip install -r requirements.txt
python main.py
# API文档: http://localhost:8000/docs
```

### 前端
```bash
cd frontend
npm install
npm run dev
# 访问: http://localhost:3000
```

## 游戏玩法

1. **登录**: 输入昵称开始游戏，获得初始角色
2. **抽卡**: 使用金币或免费次数抽取角色
3. **编队**: 选择4个角色组成战斗队伍
4. **战斗**: 自动回合制战斗，享受搞笑战报
5. **排行**: 查看战绩排名，截图发群分享

## 角色阵营

- 🟦 **扬州**: 高战、复仇、忠诚、爆发
- 🟧 **战氏**: 骗吃骗喝、偷钱、内鬼
- 🟪 **天玑**: 乐子人、整合、混乱
- 🟥 **北伐**: 早期敌对，后期兄弟
- ⬛ **九歌**: 政治流、整合、召唤

## 许可证

MIT