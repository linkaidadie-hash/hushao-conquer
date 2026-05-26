<template>
  <div class="cards-view">
    <h1 class="page-title">🎴 我的卡包</h1>

    <div class="filter-bar">
      <button 
        v-for="filter in filters" 
        :key="filter.id"
        :class="['filter-btn', { active: currentFilter === filter.id }]"
        @click="currentFilter = filter.id"
      >
        {{ filter.name }}
      </button>
    </div>

    <div class="cards-grid">
      <div 
        v-for="card in filteredCards" 
        :key="card.id"
        class="card-item"
        :class="'card-rarity-' + card.rarity"
        @click="viewCard(card)"
      >
        <div class="card-avatar">
          <span class="avatar-placeholder">{{ card.name[0] }}</span>
        </div>
        <div class="card-info">
          <div class="card-name">{{ card.name }}</div>
          <div class="card-meta">
            <span class="rarity-tag">{{ card.rarity }}</span>
            <span class="level-tag">Lv.{{ card.level }}</span>
          </div>
        </div>
      </div>
    </div>

    <div v-if="!filteredCards.length" class="empty-state">
      <p>还没有{{ currentFilter === 'all' ? '' : currentFilter }}角色</p>
      <router-link to="/gacha" class="btn-primary">去抽卡</router-link>
    </div>

    <!-- 角色详情弹窗 -->
    <div v-if="selectedCard" class="card-modal" @click.self="selectedCard = null">
      <div class="modal-content" :class="'card-rarity-' + selectedCard.rarity">
        <button class="close-btn" @click="selectedCard = null">×</button>
        
        <div class="modal-header">
          <div class="modal-avatar">
            <span>{{ selectedCard.name[0] }}</span>
          </div>
          <div class="modal-title">
            <h2>{{ selectedCard.name }}</h2>
            <span class="rarity-large">{{ selectedCard.rarity }}</span>
            <span class="faction-tag">{{ getFactionName(selectedCard.faction) }}</span>
          </div>
        </div>

        <div class="modal-stats">
          <div class="stat-row">
            <span>等级: {{ selectedCard.level }}</span>
            <span>星级: {{ selectedCard.star }}★</span>
          </div>
          <div class="stat-row">
            <span>生命: {{ selectedCard.stats.hp }}</span>
            <span>攻击: {{ selectedCard.stats.atk }}</span>
          </div>
          <div class="stat-row">
            <span>防御: {{ selectedCard.stats.def }}</span>
            <span>速度: {{ selectedCard.stats.spd }}</span>
          </div>
          <div class="stat-row">
            <span>忠诚: {{ selectedCard.stats.loy }}</span>
            <span>嘴臭: {{ selectedCard.stats.mouth }}</span>
          </div>
        </div>

        <div class="modal-skills">
          <h3>技能</h3>
          <div class="skill-item">
            <span class="skill-name">{{ selectedCard.skills.active || selectedCard.skills.active1 }}</span>
          </div>
          <div class="skill-item">
            <span class="skill-name">{{ selectedCard.skills.passive }}</span>
          </div>
        </div>

        <div class="modal-desc">
          <p>{{ selectedCard.description }}</p>
        </div>

        <div class="modal-actions">
          <button @click="upgradeCard(selectedCard)" class="btn-secondary">
            升级 (消耗 {{ selectedCard.level * 50 }}金币)
          </button>
          <button @click="addToTeam(selectedCard)" class="btn-primary">
            编入队伍
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useGameStore } from '../stores/game'

const store = useGameStore()
const currentFilter = ref('all')
const selectedCard = ref(null)

const filters = [
  { id: 'all', name: '全部' },
  { id: 'SSR', name: 'SSR' },
  { id: 'SR', name: 'SR' },
  { id: 'R', name: 'R' },
  { id: 'yangzhou', name: '扬州' },
  { id: 'zhan', name: '战氏' },
  { id: 'tianji', name: '天玑' }
]

const filteredCards = computed(() => {
  if (currentFilter.value === 'all') return store.cards
  return store.cards.filter(card => {
    if (['SSR', 'SR', 'R'].includes(currentFilter.value)) {
      return card.rarity === currentFilter.value
    }
    return card.faction === currentFilter.value
  })
})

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

function viewCard(card) {
  selectedCard.value = card
}

async function upgradeCard(card) {
  const res = await store.upgradeCard(card.id)
  if (res.success) {
    alert(`升级成功！现在是Lv.${res.new_level}`)
    await store.fetchCards()
    selectedCard.value = store.cards.find(c => c.id === card.id)
  } else {
    alert(res.message)
  }
}

function addToTeam(card) {
  // 跳转到编队页
  router.push('/team')
}

onMounted(async () => {
  await store.fetchCards()
})

import { useRouter } from 'vue-router'
const router = useRouter()
</script>

<style scoped>
.cards-view {
  max-width: 1000px;
  margin: 0 auto;
}

.filter-bar {
  display: flex;
  gap: 0.5rem;
  margin-bottom: 2rem;
  flex-wrap: wrap;
  justify-content: center;
}

.filter-btn {
  background: rgba(255, 255, 255, 0.1);
  border: none;
  color: white;
  padding: 0.5rem 1rem;
  border-radius: 20px;
  cursor: pointer;
  transition: all 0.3s;
}

.filter-btn.active {
  background: #3498db;
}

.cards-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
  gap: 1rem;
}

.card-item {
  background: rgba(0, 0, 0, 0.3);
  border-radius: 10px;
  padding: 1rem;
  cursor: pointer;
  transition: all 0.3s;
}

.card-item:hover {
  transform: translateY(-5px);
}

.card-avatar {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  background: linear-gradient(135deg, #3498db, #2ecc71);
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 1rem;
}

.avatar-placeholder {
  font-size: 2rem;
  font-weight: bold;
}

.card-info {
  text-align: center;
}

.card-name {
  font-weight: bold;
  margin-bottom: 0.5rem;
}

.card-meta {
  display: flex;
  gap: 0.5rem;
  justify-content: center;
}

.rarity-tag {
  font-size: 0.8rem;
  padding: 0.1rem 0.5rem;
  border-radius: 5px;
}

.card-rarity-R .rarity-tag { background: #3498db; }
.card-rarity-SR .rarity-tag { background: #9b59b6; }
.card-rarity-SSR .rarity-tag { background: #f39c12; }

.level-tag {
  color: #95a5a6;
  font-size: 0.8rem;
}

.empty-state {
  text-align: center;
  padding: 3rem;
}

.card-modal {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.8);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 100;
}

.modal-content {
  background: #1a1a2e;
  border-radius: 20px;
  padding: 2rem;
  max-width: 500px;
  width: 90%;
  position: relative;
}

.card-rarity-SR { border: 3px solid #9b59b6; }
.card-rarity-SSR { border: 3px solid #f39c12; }

.close-btn {
  position: absolute;
  top: 1rem;
  right: 1rem;
  background: none;
  border: none;
  color: white;
  font-size: 2rem;
  cursor: pointer;
}

.modal-header {
  display: flex;
  gap: 1rem;
  margin-bottom: 1.5rem;
}

.modal-avatar {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  background: linear-gradient(135deg, #3498db, #2ecc71);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 2rem;
}

.rarity-large {
  color: #f39c12;
  margin-left: 0.5rem;
}

.faction-tag {
  color: #95a5a6;
  margin-left: 0.5rem;
}

.modal-stats {
  background: rgba(255, 255, 255, 0.05);
  padding: 1rem;
  border-radius: 10px;
  margin-bottom: 1rem;
}

.stat-row {
  display: flex;
  justify-content: space-between;
  padding: 0.3rem 0;
}

.modal-skills {
  margin-bottom: 1rem;
}

.skill-item {
  background: rgba(155, 89, 182, 0.2);
  padding: 0.5rem;
  border-radius: 5px;
  margin-top: 0.5rem;
}

.modal-desc {
  color: #bdc3c7;
  font-style: italic;
  margin-bottom: 1rem;
}

.modal-actions {
  display: flex;
  gap: 1rem;
  justify-content: center;
}
</style>