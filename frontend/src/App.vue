<template>
  <div id="app">
    <nav v-if="store.userId" class="navbar">
      <div class="nav-brand">沪少征服录</div>
      <div class="nav-user">
        <span class="gold-display">💰 {{ store.user?.gold || 0 }}</span>
        <span class="nickname">{{ store.nickname }}</span>
      </div>
      <div class="nav-links">
        <router-link to="/">首页</router-link>
        <router-link to="/gacha">抽卡</router-link>
        <router-link to="/cards">卡包</router-link>
        <router-link to="/team">编队</router-link>
        <router-link to="/map">地图</router-link>
        <router-link to="/stages">关卡</router-link>
        <router-link to="/rankings">排行</router-link>
      </div>
    </nav>

    <main class="main-content">
      <router-view />
    </main>

    <footer v-if="store.userId" class="footer">
      <div class="daily-rewards" v-if="store.dailyGoldAvailable || store.dailyFreeGachaAvailable">
        <button v-if="store.dailyGoldAvailable" @click="claimGold" class="btn-daily">领取每日金币</button>
        <button v-if="store.dailyFreeGachaAvailable" @click="claimGacha" class="btn-daily">领取免费抽卡</button>
      </div>
    </footer>
  </div>
</template>

<script setup>
import { useGameStore } from './stores/game'
import { onMounted } from 'vue'

const store = useGameStore()

onMounted(async () => {
  if (store.userId) {
    await store.fetchUser()
    await store.fetchUnlockedPools()
  }
})

async function claimGold() {
  await store.claimDailyGold()
  alert('领取成功！+300金币')
}

async function claimGacha() {
  await store.claimDailyFreeGacha()
  alert('领取成功！获得3次免费抽卡')
}
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: 'Microsoft YaHei', 'PingFang SC', sans-serif;
  background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
  color: #e8e8e8;
  min-height: 100vh;
}

#app {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.navbar {
  background: rgba(0, 0, 0, 0.6);
  padding: 1rem 2rem;
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-bottom: 2px solid #e74c3c;
}

.nav-brand {
  font-size: 1.5rem;
  font-weight: bold;
  color: #e74c3c;
  text-shadow: 0 0 10px rgba(231, 76, 60, 0.5);
}

.nav-user {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.gold-display {
  background: linear-gradient(135deg, #f39c12, #e67e22);
  padding: 0.3rem 0.8rem;
  border-radius: 20px;
  font-weight: bold;
}

.nickname {
  color: #3498db;
}

.nav-links {
  display: flex;
  gap: 1.5rem;
}

.nav-links a {
  color: #ecf0f1;
  text-decoration: none;
  padding: 0.5rem 1rem;
  border-radius: 5px;
  transition: all 0.3s;
}

.nav-links a:hover,
.nav-links a.router-link-active {
  background: rgba(231, 76, 60, 0.3);
  color: #e74c3c;
}

.main-content {
  flex: 1;
  padding: 2rem;
  max-width: 1200px;
  margin: 0 auto;
  width: 100%;
}

.footer {
  background: rgba(0, 0, 0, 0.4);
  padding: 1rem 2rem;
  text-align: center;
}

.btn-daily {
  background: linear-gradient(135deg, #27ae60, #2ecc71);
  color: white;
  border: none;
  padding: 0.8rem 1.5rem;
  border-radius: 25px;
  cursor: pointer;
  font-size: 1rem;
  margin: 0 0.5rem;
  transition: transform 0.2s;
}

.btn-daily:hover {
  transform: scale(1.05);
}

.btn-primary {
  background: linear-gradient(135deg, #e74c3c, #c0392b);
  color: white;
  border: none;
  padding: 0.8rem 2rem;
  border-radius: 25px;
  cursor: pointer;
  font-size: 1.1rem;
  transition: all 0.3s;
}

.btn-primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(231, 76, 60, 0.4);
}

.btn-secondary {
  background: linear-gradient(135deg, #3498db, #2980b9);
  color: white;
  border: none;
  padding: 0.6rem 1.5rem;
  border-radius: 20px;
  cursor: pointer;
  transition: all 0.3s;
}

.btn-secondary:hover {
  transform: translateY(-2px);
}

.card-rarity-N { border: 2px solid #95a5a6; }
.card-rarity-R { border: 2px solid #3498db; }
.card-rarity-SR { border: 2px solid #9b59b6; box-shadow: 0 0 15px rgba(155, 89, 182, 0.5); }
.card-rarity-SSR { border: 2px solid #f39c12; box-shadow: 0 0 20px rgba(243, 156, 18, 0.7); animation: glow 2s infinite; }

@keyframes glow {
  0%, 100% { box-shadow: 0 0 20px rgba(243, 156, 18, 0.7); }
  50% { box-shadow: 0 0 30px rgba(243, 156, 18, 1); }
}

.container {
  background: rgba(255, 255, 255, 0.05);
  border-radius: 15px;
  padding: 2rem;
  margin-bottom: 2rem;
}

.page-title {
  font-size: 2rem;
  color: #e74c3c;
  margin-bottom: 1.5rem;
  text-align: center;
}
</style>