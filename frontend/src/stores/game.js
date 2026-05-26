import { defineStore } from 'pinia'
import axios from 'axios'

const API_BASE = '/api'

export const useGameStore = defineStore('game', {
  state: () => ({
    userId: localStorage.getItem('userId') || null,
    nickname: localStorage.getItem('nickname') || '',
    user: null,
    cards: [],
    team: { slots: [null, null, null, null] },
    stages: [],
    dailyGoldAvailable: false,
    dailyFreeGachaAvailable: false,
    unlockedPools: []
  }),

  actions: {
    async login(nickname) {
      try {
        const res = await axios.post(`${API_BASE}/login`, { nickname })
        this.userId = res.data.user_id
        this.nickname = nickname
        localStorage.setItem('userId', this.userId)
        localStorage.setItem('nickname', nickname)
        await this.fetchUser()
        return res.data
      } catch (e) {
        console.error('Login failed:', e)
        throw e
      }
    },

    async fetchUser() {
      if (!this.userId) return
      const res = await axios.get(`${API_BASE}/user/${this.userId}`)
      this.user = res.data
      this.dailyGoldAvailable = res.data.daily_gold_available
      this.dailyFreeGachaAvailable = res.data.daily_free_gacha_available
    },

    async claimDailyGold() {
      const res = await axios.post(`${API_BASE}/user/${this.userId}/claim-daily-gold`)
      if (res.data.success) {
        await this.fetchUser()
      }
      return res.data
    },

    async claimDailyFreeGacha() {
      const res = await axios.post(`${API_BASE}/user/${this.userId}/claim-daily-gacha`)
      if (res.data.success) {
        await this.fetchUser()
      }
      return res.data
    },

    async fetchCards() {
      if (!this.userId) return
      const res = await axios.get(`${API_BASE}/cards/${this.userId}`)
      this.cards = res.data.cards
    },

    async fetchTeam() {
      if (!this.userId) return
      const res = await axios.get(`${API_BASE}/team/${this.userId}`)
      this.team = res.data
    },

    async saveTeam(slots) {
      const res = await axios.post(`${API_BASE}/team/${this.userId}`, slots)
      if (res.data.success) {
        await this.fetchTeam()
      }
      return res.data
 },

    async upgradeCard(cardId) {
      const res = await axios.post(`${API_BASE}/card/${this.userId}/upgrade`, { card_id: cardId })
      if (res.data.success) {
        await this.fetchCards()
      }
      return res.data
    },

    async fetchStages() {
      const res = await axios.get(`${API_BASE}/stages`)
      this.stages = res.data.chapters
    },

    async fetchUnlockedPools() {
      if (!this.userId) return
      const res = await axios.get(`${API_BASE}/pools/${this.userId}`)
      this.unlockedPools = res.data.unlocked_pools
    },

    async drawGacha(pool = 'normal', count = 1, isFree = false) {
      const res = await axios.post(`${API_BASE}/gacha/draw`, {
        pool,
        count,
        is_free: isFree
      }, {
        params: { user_id: this.userId }
      })
      if (res.data.success) {
        await this.fetchUser()
        await this.fetchCards()
      }
      return res.data
    },

    async startBattle(stageId) {
      const res = await axios.post(`${API_BASE}/battle/${this.userId}/start`, null, {
        params: { stage_id: stageId }
      })
      return res.data
    },

    async getReport(battleId) {
      const res = await axios.get(`${API_BASE}/battle/report/${battleId}`)
      return res.data
    },

    async getRankings() {
      const res = await axios.get(`${API_BASE}/rankings`)
      return res.data.rankings
    },

    logout() {
      this.userId = null
      this.nickname = ''
      this.user = null
      this.cards = []
      localStorage.removeItem('userId')
      localStorage.removeItem('nickname')
    }
  }
})