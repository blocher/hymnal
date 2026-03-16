import { createRouter, createWebHistory } from 'vue-router'
import { authState, checkAuth } from '../services/auth'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', name: 'home', component: () => import('../views/HomeView.vue') },
    { path: '/library', name: 'library', component: () => import('../views/LibraryView.vue') },
    { path: '/hymns/:id', name: 'hymn-detail', component: () => import('../views/HymnDetailView.vue') },
    { path: '/hymn/:id', redirect: (to) => `/hymns/${to.params.id}` },
    { path: '/choirs/map', name: 'choir-map', component: () => import('../views/ChoirMapView.vue') },
    { path: '/map', redirect: '/choirs/map' },
    { path: '/about', name: 'about', component: () => import('../views/AboutView.vue') },
    { path: '/faq', name: 'faq', component: () => import('../views/FaqView.vue') },
    { path: '/login', name: 'login', component: () => import('../views/LoginView.vue') },
    { path: '/register', name: 'register', component: () => import('../views/RegisterView.vue') },
    { path: '/password-reset', name: 'password-reset', component: () => import('../views/PasswordResetView.vue') },
    { path: '/invite/:token', name: 'invite', component: () => import('../views/InviteAcceptView.vue') },
    {
      path: '/dashboard',
      name: 'dashboard',
      component: () => import('../views/DashboardView.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/studio/:section?',
      name: 'studio',
      component: () => import('../views/StudioView.vue'),
      meta: { requiresAdmin: true },
    },
    { path: '/admin', redirect: '/studio' },
  ],
})

router.beforeEach(async (to) => {
  if (authState.loading) {
    await checkAuth()
  }

  if (to.matched.some((record) => record.meta.requiresAuth) && !authState.isAuthenticated) {
    return {
      path: '/login',
      query: { redirect: to.fullPath },
    }
  }

  if (to.matched.some((record) => record.meta.requiresAdmin) && (!authState.isAuthenticated || !authState.user?.is_admin)) {
    return '/'
  }

  return true
})

export default router
