<script setup>
import { computed, onMounted } from 'vue'
import { RouterLink, RouterView, useRoute, useRouter } from 'vue-router'
import { authState, checkAuth, logout } from './services/auth'

const route = useRoute()
const router = useRouter()

const publicLinks = [
  { label: 'Library', to: '/library' },
  { label: 'Choir Map', to: '/choirs/map' },
  { label: 'About', to: '/about' },
  { label: 'FAQ', to: '/faq' },
]

const pageIsStudio = computed(() => route.path.startsWith('/studio'))

onMounted(async () => {
  await checkAuth()
})

async function handleLogout() {
  await logout()
  router.push('/')
}
</script>

<template>
  <div class="app-shell">
    <div v-if="authState.loading" class="fixed inset-0 z-50 grid place-items-center bg-[rgba(19,15,12,0.22)] backdrop-blur-sm">
      <div class="loading-card">
        <div class="loading-glyph"></div>
        <p>Gathering the library…</p>
      </div>
    </div>

    <div class="site-backdrop"></div>

    <header class="site-header">
      <RouterLink to="/" class="brandmark">
        <span class="brandmark__eyebrow">Episcopal Hymnody</span>
        <span class="brandmark__title">Hymnal Recording Library</span>
      </RouterLink>

      <nav class="site-nav">
        <RouterLink
          v-for="link in publicLinks"
          :key="link.to"
          :to="link.to"
          class="site-nav__link"
        >
          {{ link.label }}
        </RouterLink>
      </nav>

      <div class="site-actions">
        <RouterLink
          v-if="authState.isAuthenticated"
          to="/dashboard"
          class="button button--ghost"
        >
          Dashboard
        </RouterLink>
        <RouterLink
          v-if="authState.user?.is_admin"
          to="/studio"
          class="button button--ghost"
        >
          Studio
        </RouterLink>
        <RouterLink
          v-if="!authState.isAuthenticated"
          to="/login"
          class="button button--primary"
        >
          Sign In
        </RouterLink>
        <button
          v-else
          class="button button--primary"
          type="button"
          @click="handleLogout"
        >
          Sign Out
        </button>
      </div>
    </header>

    <main :class="pageIsStudio ? 'main-shell main-shell--wide' : 'main-shell'">
      <RouterView />
    </main>

    <footer class="site-footer">
      <div>
        <p class="site-footer__title">A public archive in progress</p>
        <p class="site-footer__copy">
          Built to gather choir-led recordings of the Hymnal 1982 and Hymnal 1940.
        </p>
      </div>
      <div class="site-footer__links">
        <RouterLink to="/about">About</RouterLink>
        <RouterLink to="/faq">FAQ</RouterLink>
        <RouterLink to="/library">Explore the Library</RouterLink>
      </div>
    </footer>
  </div>
</template>
