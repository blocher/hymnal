<script setup>
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { authState, checkAuth, logout } from './services/auth'

const router = useRouter()

onMounted(async () => {
  await checkAuth()
})

async function handleLogout() {
  await logout()
  router.push('/')
}
</script>

<template>
  <div class="min-h-screen bg-stone-50 text-stone-900 font-sans antialiased">
    <div v-if="authState.loading" class="fixed inset-0 bg-white flex items-center justify-center z-50">
      <div class="animate-spin rounded-full h-12 w-12 border-b-2 border-orange-600"></div>
    </div>

    <nav v-else class="bg-white border-b border-stone-200 px-6 py-4 flex items-center justify-between shadow-sm sticky top-0 z-40">
      <div class="flex items-center gap-6">
        <div class="text-xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-orange-600 to-amber-600">
          Hymnal Recording Library
        </div>
        <div class="hidden md:flex gap-4 items-center">
          <router-link to="/" class="text-stone-600 hover:text-orange-600 font-medium transition-colors" active-class="text-orange-600">Browse</router-link>
          <router-link to="/map" class="text-stone-600 hover:text-orange-600 font-medium transition-colors" active-class="text-orange-600">Choir Map</router-link>

          <router-link v-if="authState.user?.is_admin" to="/admin" class="text-orange-600 hover:text-orange-800 font-bold transition-colors">Admin Queue</router-link>
        </div>
      </div>
      <div class="flex items-center gap-4">
        <template v-if="authState.isAuthenticated">
          <router-link to="/dashboard" class="text-sm font-medium px-4 py-2 rounded-full border border-stone-200 hover:border-orange-600 hover:text-orange-600 transition-all bg-white shadow-sm">
            Submitter Dashboard
          </router-link>
          <button @click="handleLogout" class="text-sm font-medium text-stone-500 hover:text-stone-700">Logout</button>
        </template>
        <template v-else>
          <router-link to="/login" class="text-sm font-medium px-5 py-2 rounded-full border border-orange-600 text-orange-600 hover:bg-orange-50 transition-colors shadow-sm">
            Sign In
          </router-link>
        </template>
      </div>
    </nav>
    <main v-if="!authState.loading" class="max-w-7xl mx-auto px-4 py-8 sm:px-6 lg:px-8">
      <router-view />
    </main>
  </div>
</template>
