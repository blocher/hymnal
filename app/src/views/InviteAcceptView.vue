<script setup>
import { onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '../services/api'
import { authState, checkAuth } from '../services/auth'

const route = useRoute()
const router = useRouter()

const invitation = ref(null)
const loading = ref(true)
const accepting = ref(false)
const errorMsg = ref('')
const notice = ref('')
const form = ref({
  first_name: '',
  last_name: '',
  password: '',
})

async function loadInvitation() {
  loading.value = true
  try {
    const response = await api.get(`/submissions/invitations/${route.params.token}`)
    invitation.value = response.data
  } catch (error) {
    errorMsg.value = error?.response?.data?.detail || 'Unable to load invitation.'
  } finally {
    loading.value = false
  }
}

async function acceptInvitation() {
  accepting.value = true
  errorMsg.value = ''
  try {
    await api.post(`/submissions/invitations/${route.params.token}/accept`, form.value)
    notice.value = 'Invitation accepted.'
    await checkAuth()
    router.push('/dashboard')
  } catch (error) {
    errorMsg.value = error?.response?.data?.detail || 'Could not accept invitation.'
  } finally {
    accepting.value = false
  }
}

onMounted(loadInvitation)
</script>

<template>
  <div class="auth-shell">
    <section class="auth-card" v-if="!loading && invitation">
      <p class="eyebrow">Choir invitation</p>
      <h1>Join {{ invitation.choir.choir_name }}</h1>
      <p class="lede">
        You were invited as a {{ invitation.role }}.
      </p>

      <div v-if="notice" class="message message--success">{{ notice }}</div>
      <div v-if="errorMsg" class="message message--error">{{ errorMsg }}</div>

      <form class="stack-form" @submit.prevent="acceptInvitation">
        <template v-if="!authState.isAuthenticated">
          <div class="field-grid">
            <label class="field">
              <span>First name</span>
              <input v-model="form.first_name" type="text" />
            </label>
            <label class="field">
              <span>Last name</span>
              <input v-model="form.last_name" type="text" />
            </label>
          </div>
          <label class="field">
            <span>Password</span>
            <input v-model="form.password" type="password" required />
          </label>
        </template>
        <button class="button button--primary" type="submit" :disabled="accepting">
          {{ accepting ? 'Accepting…' : 'Accept invitation' }}
        </button>
      </form>
    </section>

    <div v-else class="empty-state-card">
      <h1>Loading invitation…</h1>
      <p v-if="errorMsg">{{ errorMsg }}</p>
    </div>
  </div>
</template>
