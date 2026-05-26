import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'
import GachaView from '../views/GachaView.vue'
import CardsView from '../views/CardsView.vue'
import CardDetailView from '../views/CardDetailView.vue'
import TeamView from '../views/TeamView.vue'
import MapView from '../views/MapView.vue'
import StageView from '../views/StageView.vue'
import BattleView from '../views/BattleView.vue'
import ReportView from '../views/ReportView.vue'
import RankingView from '../views/RankingView.vue'
import NotFoundView from '../views/NotFoundView.vue'

const routes = [
  { path: '/', name: 'home', component: HomeView },
  { path: '/gacha', name: 'gacha', component: GachaView },
  { path: '/cards', name: 'cards', component: CardsView },
  { path: '/card/:id', name: 'card-detail', component: CardDetailView },
  { path: '/team', name: 'team', component: TeamView },
  { path: '/map', name: 'map', component: MapView },
  { path: '/stages', name: 'stages', component: StageView },
  { path: '/battle/:stageId', name: 'battle', component: BattleView },
  { path: '/report/:battleId', name: 'report', component: ReportView },
  { path: '/rankings', name: 'rankings', component: RankingView },
  { path: '/:pathMatch(.*)*', name: 'not-found', component: NotFoundView }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router