<template>
  <div class="team-view">
    <h1 class="page-title">👥 编队</h1>

    <div class="team-slots">
      <div 
        v-for="(slot, index) in 4" 
        :key="index"
        class="team-slot"
        :class="{ filled: store.team.slots[index] }"
      >
        <div v-if="store.team.slots[index]" class="slot-card">
          <div class="slot-avatar">{{ store.team.slots[index].name[0] }}</div>
          <div class="slot-info">
            <div class="slot-name">{{ store.team.slots[index].name }}</div>
            <div class="slot-level">Lv.{{ store.team.slots[index].level }}</div>
          </div>
          <button class="remove-btn" @click="removeFromSlot(index)">×</button>
        </div>
        <div v-else class="slot-empty" @click="openCardSelector(index)">
          <span>+</span>
          <span class="slot-hint">选择角色</span>
        </div>
      </div>
    </div>

    <div class="sync-status">
      <span v-if="isReady" class="status-ready">✅ 队伍已就绪，可以挑战</span>
      <span v-else class="status-warning">⚠️ 至少需要1名角色</span>
    </div>

    <div class="stage-select">
      <h3>选择关卡</h3>
      <div class="stage-grid">
        <div 
          v-for="stage in availableStages" 
          :key="stage.id"
          class="stage-item"
          :class="{ selected: selectedStage === stage.id }"
          @click="selectedStage = stage.id"
        >
          <span class="stage-id">{{ stage.id }}</span>
          <span class="stage-name">{{ stage.name }}</span>
          <span v-if="stage.is_boss" class="boss-tag">BOSS</span>
        </div>
      </div>
    </div>

    <button 
      class="btn-primary btn-start-battle"
      :disabled="!canStartBattle"
      @click="startBattle"
    >
      ⚔️ 开始战斗
    </button>

    <!-- 卡牌选择弹窗 -->
    <div v-if="showCardSelector" class="card-selector-modal" @click.self="showCardSelector = false">
      <div class="selector-content">
        <h3>选择角色 - 位置 {{ selectedSlotIndex + 1 }}</h3>
        <div class="selector-grid">
          <div 
            v-for="card in store.cards" 
            :key="card.id"
            class="selector-card"
            :class="'card-rarity-' + card.rarity"
            @click="selectCard(card)"
          >
            <div class="selector-avatar">{{ card.name[0] }}</div>
            <div class="selector-name">{{ card.name }}</div>
          </div>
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
const selectedStage = ref('1-1')
const showCardSelector = ref(false)
const selectedSlotIndex = ref(0)

const isReady = computed(() => {
  return store.team.slots.some(s => s)
})

const canStartBattle = computed(() => {
  return isReady.value && selectedStage.value
})

const availableStages = computed(() => {
  const stages = []
  for (const chapter of store.stages) {
    for (const stage of chapter.stages) {
      stages.push(stage)
    }
  }
  return stages
})

function openCardSelector(index) {
  selectedSlotIndex.value = index
  showCardSelector.value = true
}

async function selectCard(card) {
  const slotKey = `slot_${selectedSlotIndex.value + 1}`
  await store.saveTeam({ [slotKey]: card.id })
  await store.fetchTeam()
  showCardSelector.value = false
}

async function removeFromSlot(index) {
  const slots = [null, null, null, null]
  for (let i = 0; i < 4; i++) {
    if (i !== index && store.team.slots[i]) {
      slots[i] = store.team.slots[i].card_id
    }
  }
  await store.saveTeam({
    slot_1: slots[0],
    slot_2: slots[1],
    slot_3: slots[2],
    slot_4: slots[3]
  })
  await store.fetchTeam()
}

async function startBattle() {
  if (!canStartBattle.value) return
  router.push(`/battle/${selectedStage.value}`)
}

onMounted(async () => {
  await store.fetchTeam()
  await store.fetchStages()
})
</script>

<style scoped>
.team-view {
  max-width: 800px;
  margin: 0 auto;
}

.team-slots {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 1rem;
  margin-bottom: 2rem;
}

.team-slot {
  aspect-ratio: 3/4;
}

.slot-card, .slot-empty {
  width: 100%;
  height: 100%;
  border-radius: 15px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  position: relative;
}

.slot-card {
  background: linear-gradient(135deg, #2c3e50, #34495e);
  border: 2px solid #3498db;
}

.slot-empty {
  background: rgba(255, 255, 255, 0.05);
  border: 2px dashed #95a5a6;
  color: #95a5a6;
}

.slot-empty span:first-child {
  font-size: 3rem;
}

.slot-avatar {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  background: linear-gradient(135deg, #e74c3c, #c0392b);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.5rem;
  font-weight: bold;
  margin-bottom: 0.5rem;
}

.slot-name {
  font-weight: bold;
}

.slot-level {
  color: #95a5a6;
}

.remove-btn {
  position: absolute;
  top: 0.5rem;
  right: 0.5rem;
  background: #e74c3c;
  border: none;
  color: white;
  width: 25px;
  height: 25px;
  border-radius: 50%;
  cursor: pointer;
}

.sync-status {
  text-align: center;
  padding: 1rem;
  margin-bottom: 2rem;
}

.status-ready {
  color: #2ecc71;
  font-size: 1.2rem;
}

.status-warning {
  color: #f39c12;
}

.stage-select {
  margin-bottom: 2rem;
}

.stage-select h3 {
  margin-bottom: 1rem;
}

.stage-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(120px, 1fr));
  gap: 0.5rem;
}

.stage-item {
  background: rgba(255, 255, 255, 0.05);
  padding: 0.8rem;
  border-radius: 10px;
  cursor: pointer;
  text-align: center;
  transition: all 0.3s;
}

.stage-item:hover {
  background: rgba(255, 255, 255, 0.1);
}

.stage-item.selected {
  background: #3498db;
}

.stage-id {
  font-weight: bold;
  color: #3498db;
  display: block;
}

.stage-item.selected .stage-id {
  color: white;
}

.stage-name {
  font-size: 0.9rem;
  color: #95a5a6;
}

.boss-tag {
  background: #e74c3c;
  color: white;
  padding: 0.1rem 0.5rem;
  border-radius: 5px;
  font-size: 0.7rem;
  display: inline-block;
  margin-top: 0.3rem;
}

.btn-start-battle {
  width: 100%;
  padding: 1.2rem;
  font-size: 1.3rem;
}

.card-selector-modal {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.9);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 100;
}

.selector-content {
  background: #1a1a2e;
  border-radius: 20px;
  padding: 2rem;
  max-width: 600px;
  width: 90%;
}

.selector-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(100px, 1fr));
  gap: 1rem;
  margin-top: 1rem;
  max-height: 400px;
  overflow-y: auto;
}

.selector-card {
  background: rgba(0, 0, 0, 0.3);
  padding: 1rem;
  border-radius: 10px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s;
}

.selector-card:hover {
  transform: scale(1.05);
}

.selector-avatar {
  width: 50px;
  height: 50px;
  border-radius: 50%;
  background: linear-gradient(135deg, #3498db, #2ecc71);
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 0.5rem;
  font-weight: bold;
}
</style>