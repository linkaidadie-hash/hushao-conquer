<template>
  <div class="stages-view">
    <h1 class="page-title">🏰 剧情关卡</h1>

    <!-- 当前主题 -->
    <div class="weekly-theme">
      <div class="theme-badge">第{{ currentWeek }}周主题</div>
      <h2>{{ weeklyTheme.name }}</h2>
      <p>{{ weeklyTheme.description }}</p>
      <div class="theme-effects">
        <span v-for="effect in weeklyTheme.effects" :key="effect" class="effect-tag">
          {{ effect }}
        </span>
      </div>
    </div>

    <div class="chapters">
      <div v-for="chapter in store.stages" :key="chapter.id" class="chapter-section">
        <div class="chapter-header">
          <h3>第{{ chapter.id }}章：{{ chapter.name }}</h3>
          <p>{{ chapter.description }}</p>
        </div>

        <div class="stages-grid">
          <div 
            v-for="stage in chapter.stages" 
            :key="stage.id"
            class="stage-card"
            :class="{ locked: isLocked(stage), boss: stage.is_boss }"
            @click="goToBattle(stage)"
          >
            <div class="stage-number">{{ stage.id }}</div>
            <div class="stage-info">
              <div class="stage-name">{{ stage.name }}</div>
              <div class="stage-rewards">
                <span>💰 {{ stage.rewards.gold }}</span>
              </div>
            </div>
            <div v-if="stage.is_boss" class="boss-indicator">🔥 BOSS</div>
            <div v-if="isLocked(stage)" class="lock-overlay">
              <span>🔒 前置关卡未通关</span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 每日热点 -->
    <div class="daily-hot">
      <h3>📰 今日热点</h3>
      <div class="hot-events">
        <div v-for="hot in dailyHots" :key="hot.id" class="hot-item">
          <span class="hot-icon">{{ hot.icon }}</span>
          <span class="hot-text">{{ hot.text }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useGameStore } from '../stores/game'
import { useRouter } from 'vue-router'

const store = useGameStore()
const router = useRouter()

const currentWeek = ref(1)

const weeklyTheme = computed(() => {
  const themes = [
    {
      name: '烧烤危机',
      description: '天玑寒江雪的烧烤摊又开张了，这次他带了新帮手。',
      effects: ['敌方偷钱+20%', '烧烤事件概率翻倍', '林开被骗概率+30%']
    },
    {
      name: '饭桌风云',
      description: '战氏家族全员出动，饭票系统全面激活。',
      effects: ['战氏羁绊效果翻倍', '饭票生成+2', '摸鱼层数加快']
    },
    {
      name: '整合风暴',
      description: '九歌皮神发布整合公告，忠诚系统动荡不安。',
      effects: ['敌方降忠诚效果+50%', '整合触发概率+30%', '查账收益+20%']
    },
    {
      name: '宿敌变兄弟',
      description: '北伐三兄弟上线，考验扬州高战的时刻到了。',
      effects: ['北伐速度+20%', '前三回合增伤', '林开存活触发特殊剧情']
    }
  ]
  return themes[currentWeek.value % themes.length]
})

const dailyHots = ref([
  { id: 1, icon: '🔥', text: '天玑寒江雪在群里发了烧烤摊位坐标' },
  { id: 2, icon: '📢', text: '九歌皮神：今晚进行同盟整合，请做好准备' },
  { id: 3, icon: '🎉', text: '战风云饭局开席，宣称本次要吃回本' },
  { id: 4, icon: '⚠️', text: '系统提示：B林正在频繁查看聊天记录' }
])

function isLocked(stage) {
  // 第一关不锁定
  if (stage.id === '1-1') return false
  
  // 检查前置关卡
  const parts = stage.id.split('-')
  const chapter = parseInt(parts[0])
  const num = parseInt(parts[1])
  
  if (num === 1) return false
  
  const prevStageId = `${chapter}-${num - 1}`
  // 简化检查，实际应该查数据库
  return false
}

function goToBattle(stage) {
  router.push(`/battle/${stage.id}`)
}

onMounted(async () => {
  await store.fetchStages()
})
</script>

<style scoped>
.stages-view {
  max-width: 1000px;
  margin: 0 auto;
}

.weekly-theme {
  background: linear-gradient(135deg, rgba(231, 76, 60, 0.3), rgba(155, 89, 182, 0.3));
  padding: 2rem;
  border-radius: 15px;
  margin-bottom: 2rem;
  text-align: center;
  border: 2px solid #e74c3c;
}

.theme-badge {
  background: #e74c3c;
  display: inline-block;
  padding: 0.3rem 1rem;
  border-radius: 20px;
  font-size: 0.9rem;
  margin-bottom: 1rem;
}

.weekly-theme h2 {
  color: #f39c12;
  font-size: 1.8rem;
  margin-bottom: 0.5rem;
}

.theme-effects {
  display: flex;
  gap: 0.5rem;
  justify-content: center;
  margin-top: 1rem;
  flex-wrap: wrap;
}

.effect-tag {
  background: rgba(0, 0, 0, 0.3);
  padding: 0.3rem 0.8rem;
  border-radius: 15px;
  font-size: 0.9rem;
}

.chapters {
  margin-bottom: 2rem;
}

.chapter-section {
  margin-bottom: 2rem;
}

.chapter-header {
  background: rgba(255, 255, 255, 0.05);
  padding: 1rem;
  border-radius: 10px;
  margin-bottom: 1rem;
}

.chapter-header h3 {
  color: #3498db;
  margin-bottom: 0.3rem;
}

.chapter-header p {
  color: #95a5a6;
  font-size: 0.9rem;
}

.stages-grid {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 0.8rem;
}

.stage-card {
  background: rgba(0, 0, 0, 0.3);
  padding: 1rem;
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.3s;
  position: relative;
}

.stage-card:hover:not(.locked) {
  background: rgba(52, 152, 219, 0.3);
  transform: translateY(-3px);
}

.stage-card.boss {
  border: 2px solid #e74c3c;
  background: rgba(231, 76, 60, 0.1);
}

.stage-number {
  font-size: 1.5rem;
  font-weight: bold;
  color: #3498db;
}

.stage-name {
  font-size: 0.9rem;
  margin: 0.5rem 0;
}

.stage-rewards {
  font-size: 0.8rem;
  color: #f39c12;
}

.boss-indicator {
  position: absolute;
  top: -0.5rem;
  right: -0.5rem;
  background: #e74c3c;
  color: white;
  padding: 0.2rem 0.5rem;
  border-radius: 10px;
  font-size: 0.7rem;
}

.lock-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.7);
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 10px;
  font-size: 0.8rem;
  color: #95a5a6;
}

.daily-hot {
  background: rgba(255, 255, 255, 0.05);
  padding: 1.5rem;
  border-radius: 15px;
}

.daily-hot h3 {
  color: #e74c3c;
  margin-bottom: 1rem;
}

.hot-events {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.hot-item {
  display: flex;
  align-items: center;
  gap: 0.8rem;
  padding: 0.8rem;
  background: rgba(0, 0, 0, 0.2);
  border-radius: 8px;
}

.hot-icon {
  font-size: 1.5rem;
}

.hot-text {
  color: #ecf0f1;
}
</style>