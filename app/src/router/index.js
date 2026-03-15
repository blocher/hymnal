import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: () => import('../views/HomeView.vue')
    },
    {
      path: '/hymn/:id',
      name: 'hymn-detail',
      component: () => import('../views/HymnDetailView.vue')
    },
    {
      path: '/map',
      name: 'map',
      component: () => import('../views/ChoirMapView.vue')
    },
    {
      path: '/dashboard',
      name: 'dashboard',
      component: () => import('../views/DashboardView.vue'),
      meta: { requiresAuth: true }
    },
    {
      path: '/admin',
      name: 'admin-queue',
      component: () => import('../views/AdminQueue.vue'),
      meta: { requiresAdmin: true }
    }
  ]
})

export default router
