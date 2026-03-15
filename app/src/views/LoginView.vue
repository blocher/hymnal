<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { login } from '../services/auth'

const router = useRouter()
const email = ref('')
const password = ref('')
const errorMsg = ref('')
const loading = ref(false)

async function handleLogin() {
  loading.value = true
  errorMsg.value = ''

  const result = await login(email.value, password.value)
  if (result.success) {
    router.push('/dashboard')
  } else {
    errorMsg.value = result.error
  }
  loading.value = false
}
</script>

<template>
  <div class="max-w-md mx-auto mt-12 bg-white p-8 rounded-2xl shadow-sm border border-stone-100 animate-in fade-in transition-all">
    <h1 class="text-3xl font-extrabold text-stone-900 mb-6 text-center">Sign In</h1>

    <div v-if="errorMsg" class="mb-6 p-4 bg-red-50 text-red-700 rounded-xl text-sm font-medium">
      {{ errorMsg }}
    </div>

    <form @submit.prevent="handleLogin" class="space-y-6">
      <div>
        <label class="block text-sm font-semibold text-stone-700 mb-2">Email</label>
        <input
          v-model="email"
          type="email"
          required
          class="block w-full px-4 py-3 border border-stone-200 rounded-xl bg-stone-50 focus:bg-white focus:outline-none focus:ring-2 focus:ring-orange-500 transition-colors"
          placeholder="chorister@example.com"
        />
      </div>

      <div>
        <label class="block text-sm font-semibold text-stone-700 mb-2">Password</label>
        <input
          v-model="password"
          type="password"
          required
          class="block w-full px-4 py-3 border border-stone-200 rounded-xl bg-stone-50 focus:bg-white focus:outline-none focus:ring-2 focus:ring-orange-500 transition-colors"
          placeholder="••••••••"
        />
      </div>

      <button
        type="submit"
        :disabled="loading"
        class="w-full bg-orange-600 hover:bg-orange-700 disabled:opacity-50 text-white font-bold py-3 px-4 rounded-xl transition-colors shadow-sm"
      >
        <span v-if="loading">Signing in...</span>
        <span v-else>Continue</span>
      </button>
    </form>
  </div>
</template>
