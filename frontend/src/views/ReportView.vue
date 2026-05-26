<template>
  <div class="report-view">
    <h1 class="page-title">📜 战报</h1>

    <div v-if="report" class="report-content">
      <div class="report-header">
        <div class="report-stage">{{ report.stage_id }}</div>
        <div class="report-result" :class="{ victory: report.victory, defeat: !report.victory }">
          {{ report.victory ? '胜利' : '失败' }}
        </div>
      </div>

      <div class="report-stats">
        <div class="stat-item">
          <span class="stat-icon">⚔️</span>
          <span class="stat-value">{{ report.round }}</span>
          <span class="stat-label">回合数</span>
        </div>
        <div class="stat-item">
          <span class="stat-icon">🗡️</span>
          <span class="stat-value">{{ report.mvp }}</span>
          <span class="stat-label">MVP</span>
        </div>
        <div class="stat-item">
          <span class="stat-icon">💰</span>
          <span class="stat-value">+{{ report.reward_gold || 0 }}</span>
          <span class="stat-label">金币</span>
        </div>
      </div>

      <div class="battle-log-section">
        <h3>战斗过程</h3>
        <div class="log-entries">
          <div v-for="(log, index) in report.battle_log" :key="index" class="log-entry">
            <span class="log-round">[{{ log.round }}]</span>
            <span class="log-text">{{ log.message }}</span>
          </div>
        </div>
      </div>

      <div v-if="report.random_events?.length" class="random-events-section">
        <h3>🎭 随机名场面</h3>
        <div class="event-entries">
          <div v-for="(event, index) in report.random_events" :key="index" class="event-entry">
            <span class="event-round">第{{ event.round }}回合</span>
            <span class="event-name">{{ event.event.name }}</span>
            <span class="event-desc">{{ event.event.description }}</span>
          </div>
        </div>
      </div>

      <div class="report-comment">
        <h3>系统点评</h3>
        <p class="comment-text">{{ reportComment }}</p>
      </div>

      <div class="report-actions">
        <button @click="shareReport" class="btn-secondary">📤 分享战报</button>
        <button @click="$router.push('/stages')" class="btn-primary">继续闯关</button>
      </div>
    </div>

    <div v-else class="loading">加载中...</div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { useGameStore } from '../stores/game'

const route = useRoute()
const store = useGameStore()
const report = ref(null)

const reportComment = computed(() => {
  if (!report.value) return ''
  
  if (report.value.victory) {
    const comments = [
      '恋爱脑可以有，转账需谨慎。',
      '烧烤骗局成功破解，但钱包已经空了。',
      '饭桌风云告一段落，下次记得带钱包。',
      '整合大会召开，你成功存活！',
      '宿敌变兄弟，北伐认可了你。',
      '今天的战报很精彩，截图发群里吧。'
    ]
    return comments[Math.floor(Math.random() * comments.length)]
  } else {
    const comments = [
      '金币不够，下次多带点。',
      '烧烤摊太狠了，下次带红共来。',
      '饭局没蹭到，还亏了钱。',
      '整合失败，需要更强的阵容。',
      '北伐太猛了，再练练吧。'
    ]
    return comments[Math.floor(Math.random() * comments.length)]
  }
})

async function shareReport() {
  const text = `【沪少征服录·战报】\n关卡：${report.value.stage_id}\n结果：${report.value.victory ? '胜利' : '失败'}\nMVP：${report.value.mvp}\n${reportComment.value}`
  
  try {
    await navigator.clipboard.writeText(text)
    alert('战报已复制到剪贴板！')
  } catch (e) {
    alert('分享功能暂不可用')
  }
}

onMounted(async () => {
  const battleId = route.params.battleId
  report.value = await store.getReport(battleId)
})
</script>

<style scoped>
.report-view {
  max-width: 800px;
  margin: 0 auto;
}

.report-content {
  background: rgba(255, 255, 255, 0.05);
  border-radius: 15px;
  padding: 2rem;
}

.report-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
  padding-bottom: 1rem;
  border-bottom: 2px solid rgba(255, 255, 255, 0.1);
}

.report-stage {
  font-size: 1.5rem;
  font-weight: bold;
}

.report-result {
  font-size: 1.2rem;
  font-weight: bold;
  padding: 0.5rem 1rem;
  border-radius: 10px;
}

.report-result.victory {
  background: rgba(46, 204, 113, 0.2);
  color: #2ecc71;
}

.report-result.defeat {
  background: rgba(231, 76, 60, 0.2);
  color: #e74c3c;
}

.report-stats {
  display: flex;
  justify-content: center;
  gap: 3rem;
  margin-bottom: 2rem;
}

.stat-item {
  text-align: center;
}

.stat-icon {
  font-size: 1.5rem;
  display: block;
}

.stat-value {
  font-size: 1.5rem;
  font-weight: bold;
  color: #f39c12;
}

.stat-label {
  color: #95a5a6;
  font-size: 0.9rem;
}

.battle-log-section,
.random-events-section,
.report-comment {
  margin-bottom: 2rem;
}

h3 {
  color: #3498db;
  margin-bottom: 1rem;
}

.log-entries {
  background: rgba(0, 0, 0, 0.3);
  padding: 1rem;
  border-radius: 10px;
  max-height: 300px;
  overflow-y: auto;
}

.log-entry {
  padding: 0.3rem 0;
  font-size: 0.9rem;
}

.log-round {
  color: #3498db;
  margin-right: 0.5rem;
}

.event-entries {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.event-entry {
  background: rgba(231, 76, 60, 0.1);
  padding: 1rem;
  border-radius: 10px;
  border-left: 3px solid #e74c3c;
}

.event-round {
  color: #e74c3c;
  font-weight: bold;
  margin-right: 0.5rem;
}

.event-name {
  font-weight: bold;
  color: #f39c12;
}

.event-desc {
  display: block;
  color: #95a5a6;
  font-size: 0.9rem;
  margin-top: 0.3rem;
}

.comment-text {
  background: rgba(243, 156, 18, 0.1);
  padding: 1.5rem;
  border-radius: 10px;
  font-size: 1.1rem;
  font-style: italic;
  text-align: center;
}

.report-actions {
  display: flex;
  gap: 1rem;
  justify-content: center;
}

.loading {
  text-align: center;
  padding: 3rem;
  color: #95a5a6;
}
</style>