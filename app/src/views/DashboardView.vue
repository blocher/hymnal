<script setup>
import { onMounted, ref } from 'vue'
import { RouterLink } from 'vue-router'
import api from '../services/api'
import { authState } from '../services/auth'

const loading = ref(true)
const dashboard = ref({
  claims: [],
  recordings: [],
  choirs: [],
  invitations: [],
})
const creatingChoir = ref(false)
const sendingInvite = ref(false)
const choirForm = ref({
  choir_name: '',
  church_or_organization_name: '',
  city: '',
  state: '',
  street: '',
  zip_code: '',
  description: '',
  url: '',
})
const inviteForm = ref({
  choir_id: '',
  email: '',
  role: 'Member',
})
const errorMsg = ref('')
const notice = ref('')

async function loadDashboard() {
  loading.value = true
  try {
    const response = await api.get('/submissions/dashboard')
    dashboard.value = response.data
    if (!inviteForm.value.choir_id && response.data.choirs?.length) {
      inviteForm.value.choir_id = response.data.choirs[0].uuid
    }
  } catch (error) {
    console.error('Failed to load dashboard', error)
    errorMsg.value = 'Failed to load dashboard data.'
  } finally {
    loading.value = false
  }
}

async function createChoir() {
  creatingChoir.value = true
  errorMsg.value = ''
  notice.value = ''
  try {
    await api.post('/submissions/choirs', choirForm.value)
    choirForm.value = {
      choir_name: '',
      church_or_organization_name: '',
      city: '',
      state: '',
      street: '',
      zip_code: '',
      description: '',
      url: '',
    }
    await loadDashboard()
    notice.value = 'Choir created.'
  } catch (error) {
    errorMsg.value = error?.response?.data?.detail || 'Could not create choir.'
  } finally {
    creatingChoir.value = false
  }
}

async function acceptInvitation(token) {
  try {
    await api.post(`/submissions/invitations/${token}/accept`, {})
    await loadDashboard()
    notice.value = 'Invitation accepted.'
  } catch (error) {
    errorMsg.value = error?.response?.data?.detail || 'Could not accept invitation.'
  }
}

async function sendInvitation() {
  sendingInvite.value = true
  errorMsg.value = ''
  notice.value = ''
  try {
    await api.post(`/submissions/choirs/${inviteForm.value.choir_id}/invitations`, {
      email: inviteForm.value.email,
      role: inviteForm.value.role,
    })
    inviteForm.value.email = ''
    inviteForm.value.role = 'Member'
    notice.value = 'Invitation sent.'
    await loadDashboard()
  } catch (error) {
    errorMsg.value = error?.response?.data?.detail || 'Could not send invitation.'
  } finally {
    sendingInvite.value = false
  }
}

onMounted(loadDashboard)
</script>

<template>
  <div class="page-stack">
    <section class="section-panel">
      <p class="eyebrow">Dashboard</p>
      <h1>{{ authState.user?.first_name || authState.user?.email }}</h1>
      <p class="lede">Track your claims, uploads, choir profiles, and invitations.</p>
      <div v-if="notice" class="message message--success">{{ notice }}</div>
      <div v-if="errorMsg" class="message message--error">{{ errorMsg }}</div>
    </section>

    <section v-if="loading" class="empty-state-card">
      <h2>Loading your dashboard…</h2>
    </section>

    <template v-else>
      <section class="section-panel section-panel--split">
        <div class="callout-card">
          <p class="eyebrow">Claims</p>
          <h2>Hymns you’ve claimed</h2>
          <div class="stack-list" v-if="dashboard.claims.length">
            <RouterLink v-for="claim in dashboard.claims" :key="claim.uuid" :to="`/hymns/${claim.hymn.uuid}`" class="stack-item">
              <div>
                <p class="stack-item__meta">{{ claim.hymn.hymnal.name }} · {{ claim.hymn.display_number }}</p>
                <h3>{{ claim.hymn.name }}</h3>
              </div>
              <span class="status-pill" :class="`status-pill--${claim.status.toLowerCase()}`">{{ claim.status }}</span>
            </RouterLink>
          </div>
          <div v-else class="empty-inline">
            <p>No claims yet.</p>
            <RouterLink to="/library" class="button button--ghost">Explore hymns</RouterLink>
          </div>
        </div>

        <div class="callout-card">
          <p class="eyebrow">Submissions</p>
          <h2>Your recordings</h2>
          <div class="stack-list" v-if="dashboard.recordings.length">
            <article v-for="recording in dashboard.recordings" :key="recording.uuid" class="stack-item">
              <div>
                <p class="stack-item__meta">{{ recording.status }}</p>
                <h3>{{ recording.choir?.choir_name || recording.user?.email || 'Submitted recording' }}</h3>
                <p class="stack-item__copy" v-if="recording.internal_notes">{{ recording.internal_notes }}</p>
              </div>
            </article>
          </div>
          <div v-else class="empty-inline">
            <p>No uploads yet.</p>
            <RouterLink to="/library" class="button button--ghost">Find a hymn</RouterLink>
          </div>
        </div>
      </section>

      <section class="section-panel section-panel--split">
        <div class="callout-card">
          <p class="eyebrow">Choirs</p>
          <h2>Your choir profiles</h2>
          <div class="stack-list" v-if="dashboard.choirs.length">
            <article v-for="choir in dashboard.choirs" :key="choir.uuid" class="stack-item">
              <div>
                <p class="stack-item__meta">{{ choir.city }}{{ choir.city && choir.state ? ', ' : '' }}{{ choir.state }}</p>
                <h3>{{ choir.choir_name }}</h3>
                <p class="stack-item__copy">{{ choir.description || 'No choir description yet.' }}</p>
              </div>
            </article>
          </div>
          <div v-else class="empty-inline">
            <p>No choirs yet.</p>
          </div>
        </div>

        <div class="callout-card">
          <p class="eyebrow">Create a choir</p>
          <h2>Register a choir profile</h2>
          <form class="stack-form" @submit.prevent="createChoir">
            <label class="field">
              <span>Choir name</span>
              <input v-model="choirForm.choir_name" type="text" required />
            </label>
            <label class="field">
              <span>Church or organization</span>
              <input v-model="choirForm.church_or_organization_name" type="text" />
            </label>
            <div class="field-grid">
              <label class="field">
                <span>City</span>
                <input v-model="choirForm.city" type="text" />
              </label>
              <label class="field">
                <span>State</span>
                <input v-model="choirForm.state" type="text" />
              </label>
            </div>
            <label class="field">
              <span>Street</span>
              <input v-model="choirForm.street" type="text" />
            </label>
            <label class="field">
              <span>ZIP code</span>
              <input v-model="choirForm.zip_code" type="text" />
            </label>
            <label class="field">
              <span>Description</span>
              <textarea v-model="choirForm.description" rows="3"></textarea>
            </label>
            <label class="field">
              <span>Website</span>
              <input v-model="choirForm.url" type="url" />
            </label>
            <button class="button button--primary" type="submit" :disabled="creatingChoir">
              {{ creatingChoir ? 'Creating…' : 'Create choir' }}
            </button>
          </form>
        </div>
      </section>

      <section class="section-panel">
        <p class="eyebrow">Invitations</p>
        <h2>Pending choir invitations</h2>
        <form v-if="dashboard.choirs.length" class="stack-form mb-4" @submit.prevent="sendInvitation">
          <div class="field-grid">
            <label class="field">
              <span>Choir</span>
              <select v-model="inviteForm.choir_id">
                <option v-for="choir in dashboard.choirs" :key="choir.uuid" :value="choir.uuid">
                  {{ choir.choir_name }}
                </option>
              </select>
            </label>
            <label class="field">
              <span>Role</span>
              <select v-model="inviteForm.role">
                <option value="Member">Member</option>
                <option value="Manager">Manager</option>
              </select>
            </label>
          </div>
          <label class="field">
            <span>Invite by email</span>
            <input v-model="inviteForm.email" type="email" required />
          </label>
          <button class="button button--ghost" type="submit" :disabled="sendingInvite">
            {{ sendingInvite ? 'Sending…' : 'Send invitation' }}
          </button>
        </form>
        <div v-if="dashboard.invitations.length" class="stack-list">
          <article v-for="invite in dashboard.invitations" :key="invite.uuid" class="stack-item">
            <div>
              <p class="stack-item__meta">{{ invite.role }} · expires {{ invite.expires_at.slice(0, 10) }}</p>
              <h3>{{ invite.choir.choir_name }}</h3>
            </div>
            <button
              v-if="invite.status === 'Pending'"
              class="button button--primary"
              type="button"
              @click="acceptInvitation(invite.token)"
            >
              Accept
            </button>
            <span v-else class="status-pill">{{ invite.status }}</span>
          </article>
        </div>
        <div v-else class="empty-inline">
          <p>No invitations right now.</p>
        </div>
      </section>
    </template>
  </div>
</template>
