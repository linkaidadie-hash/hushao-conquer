<template>
  <div class="battle-view">
    <div v-if="!battleStarted" class="battle-start">
      <h2>{{ stageInfo?.name || stageId }}</h2>
      <p>{{ stageInfo?.description }}</p>

      <div class="battle-preview">
        <div class="team-side player-side">
          <h4>我的队伍</h4>
          <div class="team-display">
            <div v-for="slot in teamSlots" :key="slot.card_id" class="team-char">
              <div class="char-avatar">{{ slot.name?.[0] || '?' }}</div>
              <div class="char-name">{{ slot.name || '空' }}</div>
            </div>
          </div>
        </div>

        <div class="vs-display">VS</div>

        <div class="team-side enemy-side">
          <h4>敌方</h4>
          <div class="team-display">
            <div v-for="enemy in enemyPreview" :key="enemy.id" class="team-char enemy">
              <div class="char-avatar">{{ enemy.name?.[0] || '?' }}</div>
              <div class="char-name">{{ enemy.name || '未知' }}</div>
            </div>
          </div>
        </div>
      </div>

      <button @click="startBattle" class="btn-primary btn-start">
        ⚔️ 开始战斗
      </button>
    </div>

    <div v-else class="battle-process">
      <div class="battle-header">
        <div class="round-info">回合 {{ currentRound }}/10</div>
        <div class="battle-timer">{{ isBattleEnd ? '战斗结束' : '进行中...' }}</div>
      </div>

      <div class="battle-field">
        <div class="field-side player-field">
          <div 
            v-for="(char, index) in playerChars" 
            :key="char.uid"
            class="field-char"
            :class="{ dead: !char.alive, boss: char.is_boss }"
          >
            <div class="char-avatar">{{ char.name?.[0] || '?' }}</div>
            <div class="char-hp-bar">
              <div class="hp-fill" :style="{ width: (char.current_hp / char.max_hp * 100) + '%' }"></div>
            </div>
            <div class="char-hp-text">{{ char.current_hp }}/{{ char.max_hp }}</div>
            <div class="char-name">{{ char.name }}</div>
            <div v-if="char.meal_tickets > 0" class="meal-tickets">
              🍖 × {{ char.meal_tickets }}
            </div>
          </div>
        </div>

        <div class="field-center">
          <div class="vs-badge">⚔️</div>
        </div>

        <div class="field-side enemy-field">
          <div 
            v-for="(char, index) in enemyChars" 
            :key="char.uid"
            class="field-char enemy"
            :class="{ dead: !char.alive, boss: char.is_boss }"
          >
            <div class="char-avatar">{{ char.name?.[0] || '?' }}</div>
            <div class="char-hp-bar">
              <div class="hp-fill enemy" :style="{ width: (char.current_hp / char.max_hp * 100) + '%' }"></div>
            </div>
            <div class="char-hp-text">{{ char.current_hp }}/{{ char.max_hp }}</div>
            <div class="char-name">{{ char.name }}</div>
            <div v-if="char.is_boss" class="boss-tag">BOSS</div>
          </div>
        </div>
      </div>

      <div class="battle-log">
        <div v-for="(log, index) in battleLogs" :key="index" class="log-entry">
          <span class="log-round">[{{ log.round }}]</span>
          <span class="log-message">{{ log.message }}</span>
        </div>
      </div>

      <div v-if="isBattleEnd" class="battle-result">
        <div class="result-banner" :class="{ victory: battleResult.victory, defeat: !battleResult.victory }">
          {{ battleResult.victory ? '🎉 胜利!' : '💀 失败' }}
        </div>
        <div class="result-stats">
          <div>存活: {{ battleResult.player_survivors?.join(', ') || '无' }}</div>
          <div>金币奖励: +{{ battleResult.reward_gold || 0 }}</div>
          <div v-if="battleResult.unlocked_pool" class="unlock-notice">
            🎁 解锁卡池: {{ battleResult.unlocked_pool }}
          </div>
        </div>
        <div class="result-actions">
          <button @click="goToReport" class="btn-secondary">查看战报</button>
          <button @click="$router.push('/stages')" class="btn-primary">返回关卡</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useGameStore } from '../stores/game'

const route = useRoute()
const router = useRouter()
const store = useGameStore()

const stageId = route.params.stageId
const stageInfo = ref(null)
const battleStarted = ref(false)
const isBattleEnd = ref(false)
const currentRound = ref(0)
const battleResult = ref(null)
const battleLogs = ref([])
const playerChars = ref([])
const enemyChars = ref([])
const teamSlots = ref([])
const enemyPreview = ref([])

onMounted(async () => {
  // 获取关卡信息
  await store.fetchStages()
  for (const chapter of store.stages) {
    for (const stage of chapter.stages) {
      if (stage.id === stageId) {
        stageInfo.value = stage
        // 加载敌方预览 - 从关卡数据获取
        enemyPreview.value = stage.enemy_team || []
        break
      }
    }
  }

  // 获取队伍
  await store.fetchTeam()
  teamSlots.value = store.team.slots.filter(s => s).map(s => ({
    card_id: s.card_id,
    name: s.name
  }))
})

async function startBattle() {
  battleStarted.value = true
  
  try {
    const result = await store.startBattle(stageId)
    battleResult.value = result
    battleLogs.value = result.battle_log || []
    currentRound.value = result.round
    
    // 解析角色状态
    // 这里简化处理，实际应该从后端获取完整状态
  } catch (e) {
    alert('战斗失败: ' + e.message)
    battleStarted.value = false
  }
  
  isBattleEnd.value = true
  await store.fetchUser()
}

function goToReport() {
  if (battleResult.value?.battle_id) {
    router.push(`/report/${battleResult.value.battle_id}`)
  }
}
</script>

<style scoped>
.battle-view {
  max-width: 900px;
  margin: 0 auto;
}

.battle-start {
  text-align: center;
}

.battle-preview {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin: 2rem 0;
  padding: 2rem;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 15px;
}

.team-side {
  flex: 1;
}

.team-side h4 {
  color: #3498db;
  margin-bottom: 1rem;
}

.team-display {
  display: flex;
  gap: 0.5rem;
  justify-content: center;
}

.team-char {
  text-align: center;
  padding: 0.5rem;
}

.team-char .char-avatar {
  width: 50px;
  height: 50px;
  border-radius: 50%;
  background: linear-gradient(135deg, #3498db, #2ecc71);
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 0.3rem;
  font-weight: bold;
}

.team-char.enemy .char-avatar {
  background: linear-gradient(135deg, #e74c3c, #c0392b);
}

.team-char .char-name {
  font-size: 0.8rem;
}

.vs-display {
  font-size: 2rem;
  color: #f39c12;
  font-weight: bold;
}

.btn-start {
  padding: 1.2rem 3rem;
  font-size: 1.3rem;
}

.battle-process {
  padding: 1rem 0;
}

.battle-header {
  display: flex;
  justify-content: space-between;
  padding: 1rem;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 10px;
  margin-bottom: 1rem;
}

.round-info {
  font-size: 1.2rem;
  font-weight: bold;
  color: #3498db;
}

.battle-field {
  display: flex;
  justify-content: space-between;
  padding: 2rem;
  background: rgba(0, 0, 0, 0.3);
  border-radius: 15px;
  min-height: 200px;
}

.field-side {
  display: flex;
  gap: 1rem;
}

.field-char {
  text-align: center;
  padding: 0.5rem;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 10px;
  min-width: 80px;
}

.field-char.dead {
  opacity: 0.3;
}

.field-char .char-avatar {
  width: 50px;
  height: 50px;
  border-radius: 50%;
  background: linear-gradient(135deg, #3498db, #2ecc71);
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 0.5rem;
  font-weight: bold;
  font-size: 1.2rem;
}

.field-char.enemy .char-avatar {
  background: linear-gradient(135deg, #e74c3c, #c0392b);
}

.char-hp-bar {
  width: 60px;
  height: 8px;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 4px;
  margin: 0 auto 0.3rem;
  overflow: hidden;
}

.hp-fill {
  height: 100%;
  background: linear-gradient(90deg, #27ae60, #2ecc71);
  transition: width 0.3s;
}

.hp-fill.enemy {
  background: linear-gradient(90deg, #c0392b, #e74c3c);
}

.char-hp-text {
  font-size: 0.7rem;
  color: #95a5a6;
}

.char-name {
  font-size: 0.8rem;
  margin-top: 0.3rem;
}

.meal-tickets {
  font-size: 0.7rem;
  color: #e67e22;
  margin-top: 0.2rem;
}

.boss-tag {
  background: #e74c3c;
  color: white;
  padding: 0.1rem 0.3rem;
  border-radius: 5px;
  font-size: 0.6rem;
  display: inline-block;
  margin-top: 0.2rem;
}

.field-center {
  display: flex;
  align-items: center;
}

.vs-badge {
  font-size: 3rem;
}

.battle-log {
  background: rgba(0, 0, 0, 0.3);
  padding: 1rem;
  border-radius: 10px;
  margin: 1rem 0;
  max-height: 200px;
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

.battle-result {
  text-align: center;
  padding: 2rem;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 15px;
}

.result-banner {
  font-size: 3rem;
  font-weight: bold;
  margin-bottom: 1rem;
}

.result-banner.victory {
  color: #2ecc71;
}

.result-banner.defeat {
  color: #e74c3c;
}

.result-stats {
  margin-bottom: 1.5rem;
}

.unlock-notice {
  color: #f39c12;
  margin-top: 0.5rem;
  font-size: 1.1rem;
}

.result-actions {
  display: flex;
  gap: 1rem;
  justify-content: center;
}
</style>