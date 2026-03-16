<script setup>
import { computed, ref } from 'vue'
import { useRoute } from 'vue-router'
import { confirmPasswordReset, requestPasswordReset } from '../services/auth'

const route = useRoute()
const email = ref('')
const password = ref('')
const loading = ref(false)
const errorMsg = ref('')
const notice = ref('')

const uid = computed(() => route.query.uid || '')
const token = computed(() => route.query.token || '')
const isConfirmMode = computed(() => Boolean(uid.value && token.value))

async function handleSubmit() {
  loading.value = true
  errorMsg.value = ''
  notice.value = ''
  const result = isConfirmMode.value
    ? await confirmPasswordReset(uid.value, token.value, password.value)
    : await requestPasswordReset(email.value)

  if (result.success) {
    notice.value = result.message
  } else {
    errorMsg.value = result.error
  }
  loading.value = false
}
</script>

<template>
  <div class="auth-shell">
    <section class="auth-card">
      <p class="eyebrow">Password reset</p>
      <h1>{{ isConfirmMode ? 'Choose a new password' : 'Reset your password' }}</h1>
      <p class="lede">
        {{ isConfirmMode ? 'Enter a new password for your account.' : 'We’ll send a reset link to the email on file.' }}
      </p>

      <div v-if="notice" class="message message--success">{{ notice }}</div>
      <div v-if="errorMsg" class="message message--error">{{ errorMsg }}</div>

      <form class="stack-form" @submit.prevent="handleSubmit">
        <label v-if="!isConfirmMode" class="field">
          <span>Email</span>
          <input v-model="email" type="email" autocomplete="email" required />
        </label>
        <label v-else class="field">
          <span>New password</span>
          <input v-model="password" type="password" autocomplete="new-password" required />
        </label>
        <button class="button button--primary" type="submit" :disabled="loading">
          {{ loading ? 'Submitting…' : (isConfirmMode ? 'Set password' : 'Send reset link') }}
        </button>
      </form>
    </section>
  </div>
</template>
