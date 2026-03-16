<script setup>
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { registerUser } from '../services/auth'

const route = useRoute()
const router = useRouter()

const form = ref({
  first_name: '',
  last_name: '',
  email: '',
  password: '',
})
const loading = ref(false)
const errorMsg = ref('')

async function handleRegister() {
  loading.value = true
  errorMsg.value = ''
  const result = await registerUser(form.value)
  if (result.success) {
    router.push(route.query.redirect || '/dashboard')
  } else {
    errorMsg.value = result.error
  }
  loading.value = false
}
</script>

<template>
  <div class="auth-shell">
    <section class="auth-card">
      <p class="eyebrow">Submitter registration</p>
      <h1>Create an account</h1>
      <p class="lede">Claim hymns, upload recordings, register choirs, and follow review status.</p>

      <div v-if="errorMsg" class="message message--error">{{ errorMsg }}</div>

      <form class="stack-form" @submit.prevent="handleRegister">
        <div class="field-grid">
          <label class="field">
            <span>First name</span>
            <input v-model="form.first_name" type="text" autocomplete="given-name" />
          </label>
          <label class="field">
            <span>Last name</span>
            <input v-model="form.last_name" type="text" autocomplete="family-name" />
          </label>
        </div>

        <label class="field">
          <span>Email</span>
          <input v-model="form.email" type="email" autocomplete="email" required />
        </label>

        <label class="field">
          <span>Password</span>
          <input v-model="form.password" type="password" autocomplete="new-password" required />
        </label>

        <button class="button button--primary" type="submit" :disabled="loading">
          {{ loading ? 'Creating account…' : 'Create account' }}
        </button>
      </form>

      <div class="auth-links">
        <RouterLink to="/login">Already have an account?</RouterLink>
      </div>
    </section>
  </div>
</template>
