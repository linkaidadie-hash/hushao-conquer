<template>
  <div class="card-detail">
    <div v-if="card" class="detail-content" :class="'card-rarity-' + card.rarity">
      <router-link to="/cards" class="back-link">← 返回卡包</router-link>
      
      <div class="card-header">
        <div class="card-avatar">{{ card.name[0] }}</div>
        <div class="card-title">
          <h2>{{ card.name }}</h2>
          <span class="rarity-badge">{{ card.rarity }}</span>
          <span class="faction-badge">{{ getFactionName(card.faction) }}</span>
        </div>
      </div>

      <div class="card-stats">
        <h3>属性</h3>
        <div class="stats-grid">
          <div class="stat-item">
            <span class="stat-label">生命</span>
            <span class="stat-value hp">{{ card.stats.hp }}</span>
          </div>
          <div class="stat-item">
            <span class="stat-label">攻击</span>
            <span class="stat-value atk">{{ card.stats.atk }}</span>
          </div>
          <div class="stat-item">
            <span class="stat-label">防御</span>
            <span class="stat-value def">{{ card.stats.def }}</span>
          </div>
          <div class="stat-item">
            <span class="stat-label">速度</span>
            <span class="stat-value spd">{{ card.stats.spd }}</span>
          </div>
          <div class="stat-item">
            <span class="stat-label">忠诚</span>
            <span class="stat-value loy">{{ card.stats.loy }}</span>
          </div>
          <div class="stat-item">
            <span class="stat-label">嘴臭</span>
            <span class="stat-value mouth">{{ card.stats.mouth }}</span>
          </div>
        </div>
      </div>

      <div class="card-skills">
        <h3>技能</h3>
        <div class="skill-list">
          <div class="skill-item">
            <span class="skill-type">主动</span>
            <span class="skill-name">{{ card.skills.active || card.skills.active1 }}</span>
          </div>
          <div class="skill-item">
            <span class="skill-type">被动</span>
            <span class="skill-name">{{ card.skills.passive }}</span>
          </div>
        </div>
      </div>

      <div class="card-description">
        <p>{{ card.description }}</p>
      </div>

      <div class="card-level-info">
        <span>等级: {{ card.level }}</span>
        <span>星级: {{ card.star }}★</span>
        <span>经验: {{ card.exp }}</span>
      </div>

      <div class="card-actions">
        <button @click="upgrade" class="btn-secondary">
          升级 ({{ card.level * 50 }}金币)
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { useGameStore } from '../stores/game'

const route = useRoute()
const store = useGameStore()
const card = ref(null)

function getFactionName(faction) {
  const names = {
    yangzhou: '扬州',
    zhan: '战氏',
    tianji: '天玑',
    beifa: '北伐',
    jiuge: '九歌'
  }
  return names[faction] || faction
}

async function upgrade() {
  if (!card.value) return
  const res = await store.upgradeCard(card.value.id)
  if (res.success) {
    alert(`升级成功！现在是Lv.${res.new_level}`)
    card.value.level = res.new_level
  } else {
    alert(res.message)
  }
}

onMounted(async () => {
  await store.fetchCards()
  card.value = store.cards.find(c => c.id === parseInt(route.params.id))
})
</script>

<style scoped>
.card-detail {
  max-width: 600px;
  margin: 0 auto;
}

.back-link {
  color: #3498db;
  display: inline-block;
  margin-bottom: 1rem;
}

.detail-content {
  background: rgba(255, 255, 255, 0.05);
  border-radius: 20px;
  padding: 2rem;
}

.card-rarity-R { border: 3px solid #3498db; }
.card-rarity-SR { border: 3px solid #9b59b6; }
.card-rarity-SSR { border: 3px solid #f39c12; }

.card-header {
  display: flex;
  gap: 1.5rem;
  margin-bottom: 2rem;
  align-items: center;
}

.card-avatar {
  width: 100px;
  height: 100px;
  border-radius: 50%;
  background: linear-gradient(135deg, #e74c3c, #c0392b);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 3rem;
  font-weight: bold;
}

.card-title h2 {
  margin-bottom: 0.5rem;
}

.rarity-badge {
  background: #f39c12;
  color: white;
  padding: 0.2rem 0.8rem;
  border-radius: 10px;
  font-size: 0.9rem;
  margin-right: 0.5rem;
}

.faction-badge {
  background: rgba(255, 255, 255, 0.2);
  padding: 0.2rem 0.8rem;
  border-radius: 10px;
  font-size: 0.9rem;
}

.card-stats, .card-skills, .card-description, .card-level-info {
  margin-bottom: 1.5rem;
}

h3 {
  color: #3498db;
  margin-bottom: 1rem;
  font-size: 1.1rem;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 1rem;
}

.stat-item {
  background: rgba(0, 0, 0, 0.3);
  padding: 0.8rem;
  border-radius: 10px;
  text-align: center;
}

.stat-label {
  display: block;
  color: #95a5a6;
  font-size: 0.8rem;
}

.stat-value {
  display: block;
  font-size: 1.3rem;
  font-weight: bold;
}

.hp { color: #e74c3c; }
.atk { color: #f39c12; }
.def { color: #3498db; }
.spd { color: #2ecc71; }
.loy { color: #9b59b6; }
.mouth { color: #e67e22; }

.skill-list {
  display: flex;
  flex-direction: column;
  gap: 0.8rem;
}

.skill-item {
  background: rgba(155, 89, 182, 0.2);
  padding: 1rem;
  border-radius: 10px;
  display: flex;
  align-items: center;
  gap: 1rem;
}

.skill-type {
  background: #9b59b6;
  padding: 0.2rem 0.5rem;
  border-radius: 5px;
  font-size: 0.8rem;
}

.skill-name {
  font-weight: bold;
}

.card-description {
  background: rgba(255, 255, 255, 0.05);
  padding: 1rem;
  border-radius: 10px;
  font-style: italic;
  color: #bdc3c7;
}

.card-level-info {
  display: flex;
  justify-content: center;
  gap: 2rem;
  padding: 1rem;
  background: rgba(0, 0, 0, 0.2);
  border-radius: 10px;
}

.card-actions {
  text-align: center;
}
</style>