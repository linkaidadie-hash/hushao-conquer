<template>
  <div class="gacha-view">
    <h1 class="page-title">🎰 抽卡</h1>
    
    <div class="pool-selector">
      <button 
        v-for="pool in availablePools" 
        :key="pool.id"
        :class="['pool-btn', { active: currentPool === pool.id }]"
        @click="selectPool(pool.id)"
      >
        {{ pool.name }}
        <span class="pool-hint">{{ pool.hint }}</span>
      </button>
    </div>

    <div v-if="result" class="result-section">
      <div class="result-cards">
        <div 
          v-for="(card, index) in result.results" 
          :key="index"
          class="result-card"
          :class="['card-rarity-' + card.rarity]"
        >
          <div class="card-glow"></div>
          <div class="card-inner">
            <div class="card-rarity-tag">{{ card.rarity }}</div>
            <div class="card-name-large">{{ card.name }}</div>
            <div class="card-faction">{{ getFactionName(card.faction) }}</div>
            <div v-if="card.is_duplicate" class="card-duplicate">
              {{ card.duplicate_to }}
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="gacha-actions">
      <button 
        @click="drawSingle" 
        :disabled="isDrawing || !canAffordSingle"
        class="btn-gacha"
      >
        单抽 (200金币)
      </button>
      <button 
        @click="drawTen" 
        :disabled="isDrawing || !canAffordTen"
        class="btn-gacha btn-gacha-ten"
      >
        十连 (1800金币)
      </button>
      <button 
        v-if="dailyFreeCount > 0"
        @click="drawFree"
        class="btn-gacha btn-gacha-free"
      >
        免费抽 ({{ dailyFreeCount }}次)
      </button>
    </div>

    <div class="pity-info">
      <div class="pity-bar">
        <span>保底进度:</span>
        <div class="pity-progress">
          <div class="pity-fill" :style="{ width: pityProgress + '%' }"></div>
        </div>
        <span>{{ pityCount }}/50 出SSR</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useGameStore } from '../stores/game'

const store = useGameStore()
const currentPool = ref('normal')
const result = ref(null)
const isDrawing = ref(false)
const dailyFreeCount = ref(0)
const pityCount = ref(0)

const availablePools = computed(() => {
  const pools = [
    { id: 'normal', name: '群友招募', hint: '日常' }
  ]
  
  if (store.unlockedPools.includes('shashaoxiaochang')) {
    pools.push({ id: 'shashaoxiaochang', name: '烧烤卡池', hint: '第一章' })
  }
  if (store.unlockedPools.includes('yangzhou_neiluan')) {
    pools.push({ id: 'yangzhou_neiluan', name: '扬州内乱', hint: '第二章' })
  }
  if (store.unlockedPools.includes('zheng_fu')) {
    pools.push({ id: 'zheng_fu', name: '整合卡池', hint: '第三章' })
  }
  
  return pools
})

const canAffordSingle = computed(() => {
  return store.user?.gold >= 200
})

const canAffordTen = computed(() => {
  return store.user?.gold >= 1800
})

const pityProgress = computed(() => {
  return Math.min(100, (pityCount.value / 50) * 100)
})

function selectPool(poolId) {
  currentPool.value = poolId
}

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

async function drawSingle() {
  if (isDrawing.value) return
  isDrawing.value = true
  try {
    const res = await store.drawGacha(currentPool.value, 1, false)
    result.value = res
    await store.fetchUser()
  } catch (e) {
    alert('金币不足')
  }
  isDrawing.value = false
}

async function drawTen() {
  if (isDrawing.value) return
  isDrawing.value = true
  try {
    const res = await store.drawGacha(currentPool.value, 10, false)
    result.value = res
    await store.fetchUser()
  } catch (e) {
    alert('金币不足')
  }
  isDrawing.value = false
}

async function drawFree() {
  if (dailyFreeCount.value <= 0) return
  isDrawing.value = true
  try {
    const res = await store.drawGacha(currentPool.value, 1, true)
    result.value = res
    dailyFreeCount.value--
    await store.fetchUser()
  } catch (e) {
    alert('领取失败')
  }
  isDrawing.value = false
}

onMounted(async () => {
  await store.fetchUnlockedPools()
  if (store.user) {
    pityCount.value = store.user.total_gacha_count % 50
  }
})
</script>

<style scoped>
.gacha-view {
  max-width: 800px;
  margin: 0 auto;
}

.pool-selector {
  display: flex;
  gap: 1rem;
  justify-content: center;
  margin-bottom: 2rem;
  flex-wrap: wrap;
}

.pool-btn {
  background: rgba(255, 255, 255, 0.1);
  border: 2px solid #3498db;
  color: white;
  padding: 0.8rem 1.5rem;
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.3s;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.pool-btn.active {
  background: #3498db;
}

.pool-hint {
  font-size: 0.8rem;
  color: #95a5a6;
}

.result-section {
  margin: 2rem 0;
}

.result-cards {
  display: flex;
  gap: 1rem;
  justify-content: center;
  flex-wrap: wrap;
}

.result-card {
  width: 150px;
  height: 200px;
  background: linear-gradient(135deg, #2c3e50, #34495e);
  border-radius: 15px;
  position: relative;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
}

.result-card.card-rarity-R { border: 3px solid #3498db; }
.result-card.card-rarity-SR { border: 3px solid #9b59b6; }
.result-card.card-rarity-SSR { border: 3px solid #f39c12; }

.card-glow {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  opacity: 0.3;
}

.result-card.card-rarity-SR .card-glow {
  background: radial-gradient(circle at center, #9b59b6, transparent);
  animation: pulse 2s infinite;
}

.result-card.card-rarity-SSR .card-glow {
  background: radial-gradient(circle at center, #f39c12, transparent);
  animation: pulse 1s infinite;
}

@keyframes pulse {
  0%, 100% { transform: scale(1); opacity: 0.3; }
  50% { transform: scale(1.2); opacity: 0.6; }
}

.card-inner {
  position: relative;
  z-index: 1;
  text-align: center;
}

.card-rarity-tag {
  font-size: 0.8rem;
  padding: 0.2rem 0.8rem;
  border-radius: 10px;
  background: rgba(0, 0, 0, 0.5);
  margin-bottom: 0.5rem;
  display: inline-block;
}

.card-rarity-R .card-rarity-tag { color: #3498db; }
.card-rarity-SR .card-rarity-tag { color: #9b59b6; }
.card-rarity-SSR .card-rarity-tag { color: #f39c12; }

.card-name-large {
  font-size: 1.5rem;
  font-weight: bold;
  margin-bottom: 0.5rem;
}

.card-faction {
  color: #95a5a6;
  font-size: 0.9rem;
}

.card-duplicate {
  margin-top: 0.5rem;
  padding: 0.3rem 0.5rem;
  background: rgba(231, 76, 60, 0.3);
  border-radius: 5px;
  font-size: 0.8rem;
  color: #e74c3c;
}

.gacha-actions {
  display: flex;
  gap: 1rem;
  justify-content: center;
  margin: 2rem 0;
  flex-wrap: wrap;
}

.btn-gacha {
  padding: 1rem 2rem;
  font-size: 1.2rem;
  border: none;
  border-radius: 30px;
  cursor: pointer;
  transition: all 0.3s;
}

.btn-gacha:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.btn-gacha:not(:disabled):hover {
  transform: scale(1.05);
}

.btn-gacha-ten {
  background: linear-gradient(135deg, #9b59b6, #8e44ad);
  color: white;
}

.btn-gacha-free {
  background: linear-gradient(135deg, #27ae60, #2ecc71);
  color: white;
}

.pity-info {
  background: rgba(255, 255, 255, 0.05);
  padding: 1rem;
  border-radius: 10px;
}

.pity-bar {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.pity-progress {
  flex: 1;
  height: 10px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 5px;
  overflow: hidden;
}

.pity-fill {
  height: 100%;
  background: linear-gradient(90deg, #e74c3c, #f39c12);
  transition: width 0.3s;
}
</style>