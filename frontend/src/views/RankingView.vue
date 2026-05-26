<template>
  <div class="ranking-view">
    <h1 class="page-title">🏆 排行榜</h1>

    <div class="ranking-tabs">
      <button 
        :class="['tab-btn', { active: currentTab === 'stage' }]"
        @click="currentTab = 'stage'"
      >
        通关榜
      </button>
      <button 
        :class="['tab-btn', { active: currentTab === 'ssr' }]"
        @click="currentTab = 'ssr'"
      >
        SSR榜
      </button>
      <button 
        :class="['tab-btn', { active: currentTab === 'gold' }]"
        @click="currentTab = 'gold'"
      >
        金币榜
      </button>
    </div>

    <div class="ranking-list">
      <div 
        v-for="(rank, index) in rankings" 
        :key="rank.user_id"
        class="ranking-item"
        :class="{ 'top-3': rank.rank <= 3 }"
      >
        <div class="rank-number">
          <span v-if="rank.rank === 1">🥇</span>
          <span v-else-if="rank.rank === 2">🥈</span>
          <span v-else-if="rank.rank === 3">🥉</span>
          <span v-else>{{ rank.rank }}</span>
        </div>
        <div class="rank-player">
          <div class="player-avatar">{{ rank.nickname[0] }}</div>
          <div class="player-info">
            <div class="player-name">{{ rank.nickname }}</div>
            <div class="player-stat">
              <span v-if="currentTab === 'stage'">通关 {{ rank.stages_cleared }} 关</span>
              <span v-else-if="currentTab === 'ssr'">拥有 {{ rank.total_ssr }} 个SSR</span>
              <span v-else>金币 {{ rank.gold }}</span>
            </div>
          </div>
        </div>
        <div class="rank-value">
          <span v-if="currentTab === 'stage'">{{ rank.stages_cleared }}</span>
          <span v-else-if="currentTab === 'ssr'">{{ rank.total_ssr }}</span>
          <span v-else>{{ rank.gold }}</span>
        </div>
      </div>

      <div v-if="!rankings.length" class="empty-rankings">
        暂无数据，快来成为第一个上榜的吧！
      </div>
    </div>

    <div class="my-ranking">
      <h3>我的排名</h3>
      <div v-if="myRanking" class="my-rank-card">
        <span class="my-rank">#{{ myRanking.rank }}</span>
        <span class="my-nickname">{{ myRanking.nickname }}</span>
        <span class="my-stat">{{ myRanking.stages_cleared }}关</span>
      </div>
      <div v-else class="no-rank">
        还没有上榜，继续加油！
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useGameStore } from '../stores/game'

const store = useGameStore()
const currentTab = ref('stage')
const rankings = ref([])
const myRanking = ref(null)

async function loadRankings() {
  const all = await store.getRankings()
  
  if (currentTab.value === 'stage') {
    rankings.value = all.sort((a, b) => b.stages_cleared - a.stages_cleared)
  } else if (currentTab.value === 'ssr') {
    rankings.value = all.sort((a, b) => b.total_ssr - a.total_ssr)
  } else {
    rankings.value = all.sort((a, b) => b.gold - a.gold)
  }
  
  rankings.value = rankings.value.map((r, i) => ({ ...r, rank: i + 1 }))
  
  // 找我的排名
  if (store.userId) {
    myRanking.value = rankings.value.find(r => r.user_id === store.userId)
  }
}

onMounted(async () => {
  await loadRankings()
})
</script>

<style scoped>
.ranking-view {
  max-width: 600px;
  margin: 0 auto;
}

.ranking-tabs {
  display: flex;
  gap: 0.5rem;
  margin-bottom: 2rem;
  justify-content: center;
}

.tab-btn {
  background: rgba(255, 255, 255, 0.1);
  border: none;
  color: white;
  padding: 0.8rem 1.5rem;
  border-radius: 25px;
  cursor: pointer;
  transition: all 0.3s;
}

.tab-btn.active {
  background: linear-gradient(135deg, #e74c3c, #c0392b);
}

.ranking-list {
  margin-bottom: 2rem;
}

.ranking-item {
  display: flex;
  align-items: center;
  padding: 1rem;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 10px;
  margin-bottom: 0.5rem;
}

.ranking-item.top-3 {
  background: linear-gradient(135deg, rgba(243, 156, 18, 0.2), rgba(243, 156, 18, 0.1));
}

.rank-number {
  width: 50px;
  font-size: 1.5rem;
  text-align: center;
}

.rank-player {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 1rem;
}

.player-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: linear-gradient(135deg, #3498db, #2ecc71);
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
}

.player-name {
  font-weight: bold;
}

.player-stat {
  color: #95a5a6;
  font-size: 0.8rem;
}

.rank-value {
  font-size: 1.5rem;
  font-weight: bold;
  color: #f39c12;
}

.empty-rankings {
  text-align: center;
  padding: 3rem;
  color: #95a5a6;
}

.my-ranking {
  background: rgba(255, 255, 255, 0.05);
  padding: 1.5rem;
  border-radius: 15px;
  text-align: center;
}

.my-ranking h3 {
  color: #3498db;
  margin-bottom: 1rem;
}

.my-rank-card {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 1rem;
}

.my-rank {
  font-size: 1.5rem;
  font-weight: bold;
  color: #f39c12;
}

.my-nickname {
  font-weight: bold;
}

.my-stat {
  color: #95a5a6;
}

.no-rank {
  color: #95a5a6;
}
</style>