<script setup>
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { login } from '../services/auth'

const route = useRoute()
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
    router.push(route.query.redirect || (result.user.is_admin ? '/studio' : '/dashboard'))
  } else {
    errorMsg.value = result.error
  }
  loading.value = false
}
</script>

<template>
  <div class="auth-shell">
    <section class="auth-card">
      <p class="eyebrow">Welcome back</p>
      <h1>Sign in</h1>
      <p class="lede">Resume your dashboard, moderation queue, or choir management.</p>

      <div v-if="errorMsg" class="message message--error">{{ errorMsg }}</div>

      <form class="stack-form" @submit.prevent="handleLogin">
        <label class="field">
          <span>Email</span>
          <input v-model="email" type="email" autocomplete="email" required />
        </label>

        <label class="field">
          <span>Password</span>
          <input v-model="password" type="password" autocomplete="current-password" required />
        </label>

        <button class="button button--primary" type="submit" :disabled="loading">
          {{ loading ? 'Signing in…' : 'Continue' }}
        </button>
      </form>

      <div class="auth-links">
        <RouterLink to="/register">Create an account</RouterLink>
        <RouterLink to="/password-reset">Forgot your password?</RouterLink>
      </div>
    </section>
  </div>
</template>
