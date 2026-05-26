<template>
  <div class="map-view">
    <h1 class="page-title">🗺️ 章节地图</h1>

    <!-- 周主题 -->
    <div class="weekly-theme">
      <div class="theme-badge">第{{ currentWeek }}周</div>
      <h2>{{ weeklyTheme.name }}</h2>
    </div>

    <!-- 章节选择 -->
    <div class="chapters-tabs">
      <button 
        v-for="chapter in chapters" 
        :key="chapter.id"
        :class="['chapter-tab', { active: currentChapter === chapter.id }]"
        @click="currentChapter = chapter.id"
      >
        第{{ chapter.id }}章
      </button>
    </div>

    <!-- 节点地图 -->
    <div class="map-container">
      <div class="map-nodes">
        <div 
          v-for="node in currentNodes" 
          :key="node.id"
          class="map-node"
          :class="['node-' + node.type, { completed: isNodeCompleted(node.id), locked: isNodeLocked(node) }]"
          @click="handleNodeClick(node)"
        >
          <div class="node-icon">
            <span v-if="node.type === 'battle'">⚔️</span>
            <span v-else-if="node.type === 'boss'">🔥</span>
            <span v-else-if="node.type === 'event'">🎭</span>
            <span v-else-if="node.type === 'shop'">🏪</span>
            <span v-else-if="node.type === 'rest'">🛋️</span>
          </div>
          <div class="node-name">{{ node.name }}</div>
          <div v-if="node.type === 'boss'" class="boss-tag">BOSS</div>
        </div>
      </div>

      <!-- 连接线 -->
      <div class="map-lines">
        <svg width="100%" height="100%">
          <path 
            v-for="(line, index) in mapLines" 
            :key="index"
            :d="line.path"
            class="map-line"
            :class="{ completed: line.completed }"
          />
        </svg>
      </div>
    </div>

    <!-- 节点详情/事件弹窗 -->
    <div v-if="selectedNode" class="node-modal" @click.self="selectedNode = null">
      <div class="modal-content">
        <button class="close-btn" @click="selectedNode = null">×</button>
        
        <!-- 事件类型 -->
        <div v-if="selectedNode.type === 'event'" class="event-content">
          <div class="event-scene" :style="{ backgroundImage: `url(${getSceneImage(selectedNode.scene_type)})` }">
            <div class="scene-overlay"></div>
            <div class="scene-text">{{ selectedNode.short_text }}</div>
          </div>
          
          <h3>{{ selectedNode.title }}</h3>
          
          <div class="event-choices">
            <button 
              v-for="(choice, index) in selectedNode.choices" 
              :key="index"
              class="choice-btn"
              @click="handleChoice(choice)"
            >
              {{ choice.text }}
            </button>
          </div>
          
          <div v-if="lastEventResult" class="event-result">
            <p>{{ lastEventResult }}</p>
          </div>
        </div>

        <!-- 商店类型 -->
        <div v-else-if="selectedNode.type === 'shop'" class="shop-content">
          <h3>{{ selectedNode.name }}</h3>
          <p>{{ selectedNode.description }}</p>
          
          <div class="shop-items">
            <div v-for="item in selectedNode.shop_items" :key="item.name" class="shop-item">
              <div class="item-name">{{ item.name }}</div>
              <div class="item-effect">{{ formatEffect(item.effect) }}</div>
              <div class="item-cost">💰 {{ item.cost }}</div>
              <button 
                class="buy-btn"
                :disabled="!canAfford(item.cost)"
                @click="buyItem(item)"
              >
                购买
              </button>
            </div>
          </div>
        </div>

        <!-- 休息类型 -->
        <div v-else-if="selectedNode.type === 'rest'" class="rest-content">
          <h3>{{ selectedNode.name }}</h3>
          <p>{{ selectedNode.description }}</p>
          <button @click="rest" class="btn-primary">休息恢复</button>
        </div>

        <!-- 战斗类型 -->
        <div v-else class="battle-content">
          <h3>{{ selectedNode.name }}</h3>
          <p>{{ selectedNode.description }}</p>
          <button @click="startBattle" class="btn-primary">开始战斗</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useGameStore } from '../stores/game'
import { useRouter } from 'vue-router'
import { getSceneImage } from '../utils/imageUtils'

const store = useGameStore()
const router = useRouter()

const currentChapter = ref(1)
const currentWeek = ref(1)
const selectedNode = ref(null)
const lastEventResult = ref('')
const completedNodes = ref(new Set())

const weeklyTheme = computed(() => {
  const themes = [
    { name: '烧烤危机' },
    { name: '饭桌风云' },
    { name: '整合风暴' },
    { name: '宿敌变兄弟' }
  ]
  return themes[currentWeek.value % themes.length]
})

const chapters = computed(() => {
  return [
    { id: 1, name: '烧烤骗局' },
    { id: 2, name: '扬州内乱' },
    { id: 3, name: '盟主之争' }
  ]
})

const currentNodes = computed(() => {
  const nodeData = {
    1: [
      { id: '1-1', type: 'battle', name: '群聊风波', required_level: 1 },
      { id: '1-2', type: 'event', name: '兄弟先转', scene_type: 'shaokao', short_text: '寒江雪：「兄弟，先转158」' },
      { id: '1-3', type: 'battle', name: '红共登场', required_level: 1 },
      { id: '1-4', type: 'shop', name: '烧烤补给店' },
      { id: '1-5', type: 'rest', name: '烧烤摊休息' },
      { id: '1-6', type: 'boss', name: 'Boss：寒江雪', required_level: 2 }
    ],
    2: [
      { id: '2-1', type: 'battle', name: '饭桌疑云', required_level: 3 },
      { id: '2-2', type: 'event', name: '蹭饭邀请', scene_type: 'fanzhuo', short_text: '战风云：「饭局开席了！」' },
      { id: '2-3', type: 'battle', name: '内奸报点', required_level: 3 },
      { id: '2-4', type: 'event', name: '盟频开骂', scene_type: 'yangzhou_mengpin', short_text: '天玑拱火人：「打起来打起来！」' },
      { id: '2-5', type: 'boss', name: 'Boss：战风云+战菲菲', required_level: 4 }
    ],
    3: [
      { id: '3-1', type: 'event', name: '权力真空', scene_type: 'zhoufu', short_text: '盟主位置空出来了...' },
      { id: '3-2', type: 'battle', name: '整合开始', required_level: 5 },
      { id: '3-3', type: 'shop', name: '九歌资源店' },
      { id: '3-4', type: 'event', name: '双方抢盟主', scene_type: 'jiuge_meeting', short_text: '天玑晴：「盟主位置，我来坐」' },
      { id: '3-5', type: 'boss', name: 'Boss：天玑晴', required_level: 6 }
    ]
  }
  return nodeData[currentChapter.value] || []
})

const mapLines = computed(() => {
  const lines = []
  const nodes = currentNodes.value
  for (let i = 0; i < nodes.length - 1; i++) {
    const completed = isNodeCompleted(nodes[i].id)
    lines.push({
      path: `M ${80 + i * 120} 60 Q ${100 + i * 120} 80 ${80 + (i + 1) * 120} 60`,
      completed
    })
  }
  return lines
})

function isNodeCompleted(nodeId) {
  return completedNodes.value.has(nodeId)
}

function isNodeLocked(node) {
  // 第一关不锁定
  if (node.id.endsWith('-1')) return false
  // 检查前置关卡
  const parts = node.id.split('-')
  const prevId = `${parts[0]}-${parseInt(parts[1]) - 1}`
  return !isNodeCompleted(prevId) && node.type !== 'event'
}

function handleNodeClick(node) {
  if (isNodeLocked(node)) {
    alert('请先完成前置关卡')
    return
  }
  selectedNode.value = node
}

function handleChoice(choice) {
  lastEventResult.value = choice.result
  
  // 应用效果
  if (choice.effect.gold) {
    store.user.gold += choice.effect.gold
  }
  if (choice.effect.status) {
    // 添加状态
  }
  
  // 延迟后进入下一个节点
  setTimeout(() => {
    completedNodes.value.add(selectedNode.value.id)
    selectedNode.value = null
    lastEventResult.value = ''
  }, 2000)
}

function buyItem(item) {
  if (store.user.gold >= item.cost) {
    store.user.gold -= item.cost
    alert(`购买成功：${item.name}`)
  }
}

function rest() {
  // 恢复效果
  alert('休息完成，生命值恢复')
  completedNodes.value.add(selectedNode.value.id)
  selectedNode.value = null
}

function startBattle() {
  completedNodes.value.add(selectedNode.value.id)
  const stageId = selectedNode.value.id
  selectedNode.value = null
  router.push(`/battle/${stageId}`)
}

function formatEffect(effect) {
  const parts = []
  if (effect.hp_restore) parts.push(`恢复${effect.hp_restore}%生命`)
  if (effect.gold) parts.push(`${effect.gold > 0 ? '+' : ''}${effect.gold}金币`)
  if (effect.status) parts.push(`获得${effect.status}`)
  if (effect.item) parts.push(`获得${effect.item}`)
  return parts.join(', ') || '暂无效果'
}

function canAfford(cost) {
  return store.user?.gold >= cost
}

onMounted(async () => {
  await store.fetchUser()
})
</script>

<style scoped>
.map-view {
  max-width: 900px;
  margin: 0 auto;
}

.weekly-theme {
  background: linear-gradient(135deg, rgba(231, 76, 60, 0.3), rgba(155, 89, 182, 0.3));
  padding: 1rem 2rem;
  border-radius: 15px;
  margin-bottom: 2rem;
  text-align: center;
}

.theme-badge {
  background: #e74c3c;
  display: inline-block;
  padding: 0.2rem 0.8rem;
  border-radius: 15px;
  font-size: 0.8rem;
  margin-bottom: 0.5rem;
}

.weekly-theme h2 {
  color: #f39c12;
  margin: 0;
}

.chapters-tabs {
  display: flex;
  gap: 0.5rem;
  margin-bottom: 2rem;
  justify-content: center;
}

.chapter-tab {
  background: rgba(255, 255, 255, 0.1);
  border: none;
  color: white;
  padding: 0.8rem 1.5rem;
  border-radius: 25px;
  cursor: pointer;
  transition: all 0.3s;
}

.chapter-tab.active {
  background: #3498db;
}

.map-container {
  position: relative;
  min-height: 200px;
  background: rgba(0, 0, 0, 0.3);
  border-radius: 15px;
  padding: 2rem;
}

.map-nodes {
  display: flex;
  justify-content: space-around;
  align-items: center;
  position: relative;
  z-index: 1;
}

.map-node {
  width: 100px;
  padding: 1rem;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 15px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s;
}

.map-node:hover:not(.locked) {
  background: rgba(52, 152, 219, 0.3);
  transform: translateY(-5px);
}

.map-node.locked {
  opacity: 0.5;
  cursor: not-allowed;
}

.map-node.completed {
  background: rgba(46, 204, 113, 0.2);
  border: 2px solid #2ecc71;
}

.node-icon {
  font-size: 2rem;
  margin-bottom: 0.5rem;
}

.node-name {
  font-size: 0.9rem;
  font-weight: bold;
}

.boss-tag {
  background: #e74c3c;
  color: white;
  padding: 0.2rem 0.5rem;
  border-radius: 10px;
  font-size: 0.7rem;
  display: inline-block;
  margin-top: 0.3rem;
}

.node-boss {
  border: 2px solid #e74c3c;
}

.map-lines {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  pointer-events: none;
}

.map-line {
  fill: none;
  stroke: rgba(255, 255, 255, 0.2);
  stroke-width: 2;
}

.map-line.completed {
  stroke: #2ecc71;
}

/* 弹窗样式 */
.node-modal {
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

.modal-content {
  background: #1a1a2e;
  border-radius: 20px;
  padding: 2rem;
  max-width: 500px;
  width: 90%;
  position: relative;
}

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

.event-scene {
  height: 150px;
  background-size: cover;
  background-position: center;
  border-radius: 10px;
  margin-bottom: 1rem;
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
}

.scene-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  border-radius: 10px;
}

.scene-text {
  position: relative;
  z-index: 1;
  color: white;
  font-size: 1rem;
  padding: 0 1rem;
  text-align: center;
}

.event-choices {
  display: flex;
  flex-direction: column;
  gap: 0.8rem;
  margin-top: 1rem;
}

.choice-btn {
  background: rgba(255, 255, 255, 0.1);
  border: 2px solid #3498db;
  color: white;
  padding: 0.8rem;
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.3s;
}

.choice-btn:hover {
  background: #3498db;
}

.event-result {
  margin-top: 1rem;
  padding: 1rem;
  background: rgba(46, 204, 113, 0.2);
  border-radius: 10px;
  font-style: italic;
}

.shop-items {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  margin-top: 1rem;
}

.shop-item {
  background: rgba(0, 0, 0, 0.3);
  padding: 1rem;
  border-radius: 10px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.item-name {
  font-weight: bold;
}

.item-effect {
  color: #95a5a6;
  font-size: 0.9rem;
}

.item-cost {
  color: #f39c12;
}

.buy-btn {
  background: #27ae60;
  border: none;
  color: white;
  padding: 0.5rem 1rem;
  border-radius: 15px;
  cursor: pointer;
}

.buy-btn:disabled {
  background: #95a5a6;
  cursor: not-allowed;
}
</style>