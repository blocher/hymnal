import { createRouter, createWebHistory } from 'vue-router'
import { authState } from '../services/auth'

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
      path: '/login',
      name: 'login',
      component: () => import('../views/LoginView.vue')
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

router.beforeEach((to, from, next) => {
  const requiresAuth = to.matched.some(record => record.meta.requiresAuth)
  const requiresAdmin = to.matched.some(record => record.meta.requiresAdmin)

  if (requiresAuth && !authState.isAuthenticated) {
    next('/login')
  } else if (requiresAdmin && (!authState.isAuthenticated || !authState.user?.is_admin)) {
    next('/')
  } else {
    next()
  }
})

export default router
