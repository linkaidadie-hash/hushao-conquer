<template>
  <div class="home">
    <div v-if="!store.userId" class="login-section">
      <h1 class="game-title">沪少征服录</h1>
      <p class="game-subtitle">一款基于群友真实率土经历改编的搞笑剧情卡牌闯关游戏</p>
      
      <div class="login-form">
        <input 
          v-model="nickname" 
          placeholder="输入你的昵称" 
          class="input-nickname"
          @keyup.enter="handleLogin"
        />
        <button @click="handleLogin" class="btn-primary">开始游戏</button>
      </div>
      
      <div class="features">
        <div class="feature-item">
          <span class="feature-icon">🎴</span>
          <span>抽卡收集</span>
        </div>
        <div class="feature-item">
          <span class="feature-icon">⚔️</span>
          <span>自动战斗</span>
        </div>
        <div class="feature-item">
          <span class="feature-icon">📜</span>
          <span>搞笑战报</span>
        </div>
      </div>
    </div>

    <div v-else class="user-home">
      <div class="welcome-section">
        <h2>欢迎回来，{{ store.nickname }}！</h2>
        <div class="stats-row">
          <div class="stat-item">
            <span class="stat-icon">💰</span>
            <span class="stat-value">{{ store.user?.gold || 0 }}</span>
            <span class="stat-label">金币</span>
          </div>
          <div class="stat-item">
            <span class="stat-icon">🎴</span>
            <span class="stat-value">{{ store.cards.length }}</span>
            <span class="stat-label">角色</span>
          </div>
          <div class="stat-item">
            <span class="stat-icon">⭐</span>
            <span class="stat-value">{{ store.user?.total_ssr_count || 0 }}</span>
            <span class="stat-label">SSR</span>
          </div>
        </div>
      </div>

      <div class="quick-actions">
        <router-link to="/gacha" class="action-card">
          <span class="action-icon">🎰</span>
          <span class="action-title">免费抽卡</span>
          <span class="action-desc" v-if="store.dailyFreeGachaAvailable">点击领取</span>
        </router-link>
        <router-link to="/team" class="action-card">
          <span class="action-icon">👥</span>
          <span class="action-title">编队挑战</span>
          <span class="action-desc">组建你的队伍</span>
        </router-link>
        <router-link to="/stages" class="action-card">
          <span class="action-icon">🏰</span>
          <span class="action-title">剧情关卡</span>
          <span class="action-desc">开始闯关</span>
        </router-link>
      </div>

      <div class="recent-cards">
        <h3>我的角色</h3>
        <div class="cards-grid">
          <div 
            v-for="card in store.cards.slice(0, 8)" 
            :key="card.id" 
            class="mini-card"
            :class="'card-rarity-' + card.rarity"
          >
            <div class="card-name">{{ card.name }}</div>
            <div class="card-level">Lv.{{ card.level }}</div>
          </div>
        </div>
        <router-link to="/cards" class="btn-secondary">查看全部</router-link>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useGameStore } from '../stores/game'

const store = useGameStore()
const nickname = ref('')

async function handleLogin() {
  if (!nickname.value.trim()) {
    alert('请输入昵称')
    return
  }
  try {
    await store.login(nickname.value)
    await store.fetchCards()
    await store.fetchTeam()
  } catch (e) {
    alert('登录失败')
  }
}
</script>

<style scoped>
.home {
  text-align: center;
}

.login-section {
  padding: 3rem 0;
}

.game-title {
  font-size: 4rem;
  color: #e74c3c;
  text-shadow: 0 0 30px rgba(231, 76, 60, 0.5);
  margin-bottom: 1rem;
}

.game-subtitle {
  font-size: 1.2rem;
  color: #bdc3c7;
  margin-bottom: 3rem;
}

.login-form {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 1rem;
}

.input-nickname {
  width: 300px;
  padding: 1rem 1.5rem;
  font-size: 1.2rem;
  border: 2px solid #3498db;
  border-radius: 30px;
  background: rgba(255, 255, 255, 0.1);
  color: white;
  text-align: center;
}

.input-nickname::placeholder {
  color: #95a5a6;
}

.features {
  display: flex;
  justify-content: center;
  gap: 3rem;
  margin-top: 3rem;
}

.feature-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.5rem;
}

.feature-icon {
  font-size: 3rem;
}

.user-home {
  padding: 2rem 0;
}

.welcome-section {
  background: linear-gradient(135deg, rgba(231, 76, 60, 0.2), rgba(52, 152, 219, 0.2));
  padding: 2rem;
  border-radius: 15px;
  margin-bottom: 2rem;
}

.welcome-section h2 {
  color: #3498db;
  margin-bottom: 1.5rem;
}

.stats-row {
  display: flex;
  justify-content: center;
  gap: 3rem;
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.stat-icon {
  font-size: 2rem;
}

.stat-value {
  font-size: 2rem;
  font-weight: bold;
  color: #f39c12;
}

.stat-label {
  color: #95a5a6;
}

.quick-actions {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 1.5rem;
  margin-bottom: 2rem;
}

.action-card {
  background: rgba(255, 255, 255, 0.1);
  padding: 2rem;
  border-radius: 15px;
  text-align: center;
  text-decoration: none;
  color: white;
  transition: all 0.3s;
}

.action-card:hover {
  background: rgba(255, 255, 255, 0.2);
  transform: translateY(-5px);
}

.action-icon {
  font-size: 3rem;
  display: block;
  margin-bottom: 1rem;
}

.action-title {
  font-size: 1.3rem;
  font-weight: bold;
  display: block;
  margin-bottom: 0.5rem;
}

.action-desc {
  color: #95a5a6;
  font-size: 0.9rem;
}

.recent-cards {
  background: rgba(255, 255, 255, 0.05);
  padding: 2rem;
  border-radius: 15px;
}

.recent-cards h3 {
  margin-bottom: 1.5rem;
  color: #3498db;
}

.cards-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 1rem;
  margin-bottom: 1.5rem;
}

.mini-card {
  background: rgba(0, 0, 0, 0.3);
  padding: 1rem;
  border-radius: 10px;
  text-align: center;
}

.card-name {
  font-weight: bold;
  margin-bottom: 0.3rem;
}

.card-level {
  color: #95a5a6;
  font-size: 0.9rem;
}
</style>