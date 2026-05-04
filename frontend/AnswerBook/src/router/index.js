import { createRouter, createWebHistory } from 'vue-router'

import LandingView from '../views/LandingView.vue'
import HomeView from '../views/HomeView.vue'
import BookView from '../views/BookView.vue'
import ResultView from '../views/ResultView.vue'

const routes = [
  {
    path: '/',
    name: 'landing',
    component: LandingView
  },
  {
    path: '/home',
    name: 'home',
    component: HomeView
  },
  {
    path: '/book',
    name: 'book',
    component: BookView
  },
  {
    path: '/result',
    name: 'result',
    component: ResultView
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router