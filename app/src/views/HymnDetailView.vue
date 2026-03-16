<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '../services/api'
import { authState } from '../services/auth'

const route = useRoute()
const router = useRouter()

const hymn = ref(null)
const dashboard = ref(null)
const loading = ref(true)
const notice = ref('')
const errorMsg = ref('')
const claiming = ref(false)
const uploading = ref(false)
const showUploadForm = ref(false)

const selectedChoirId = ref('')
const performerDetails = ref('')
const releaseConsent = ref(false)
const audioFile = ref(null)

const apiBase = import.meta.env.VITE_API_URL || 'http://localhost:8000/api'
const mediaBase = apiBase.replace(/\/api\/?$/, '')

const scoreUrl = computed(() => buildMediaUrl(hymn.value?.score))
const organUrl = computed(() => buildMediaUrl(hymn.value?.organ_music))
const isPdf = computed(() => /\.pdf$/i.test(hymn.value?.score || ''))
const canUpload = computed(() => hymn.value?.can_upload && authState.isAuthenticated)

function buildMediaUrl(path) {
  if (!path) return null
  if (path.startsWith('http://') || path.startsWith('https://')) return path
  return `${mediaBase}${path.startsWith('/') ? '' : '/'}${path}`
}

async function loadHymn() {
  loading.value = true
  try {
    const response = await api.get(`/core/hymns/${route.params.id}`)
    hymn.value = response.data
  } catch (error) {
    console.error('Failed to load hymn', error)
    errorMsg.value = 'Unable to load hymn details.'
  } finally {
    loading.value = false
  }
}

async function loadDashboard() {
  if (!authState.isAuthenticated) return
  try {
    const response = await api.get('/submissions/dashboard')
    dashboard.value = response.data
    selectedChoirId.value = response.data.choirs?.[0]?.uuid || ''
  } catch (error) {
    console.error('Failed to load dashboard data', error)
  }
}

async function claimHymn() {
  if (!authState.isAuthenticated) {
    router.push({ path: '/login', query: { redirect: route.fullPath } })
    return
  }
  claiming.value = true
  notice.value = ''
  errorMsg.value = ''
  try {
    await api.post(`/submissions/claims?hymn_id=${route.params.id}`)
    notice.value = 'Hymn claimed. You can track it from your dashboard.'
    await Promise.all([loadHymn(), loadDashboard()])
  } catch (error) {
    errorMsg.value = error?.response?.data?.detail || 'Could not claim hymn.'
  } finally {
    claiming.value = false
  }
}

async function uploadRecording() {
  if (!authState.isAuthenticated) {
    router.push({ path: '/login', query: { redirect: route.fullPath } })
    return
  }
  if (!audioFile.value) {
    errorMsg.value = 'Choose an audio file before uploading.'
    return
  }
  uploading.value = true
  notice.value = ''
  errorMsg.value = ''
  try {
    const formData = new FormData()
    formData.append('hymn_id', route.params.id)
    if (selectedChoirId.value) formData.append('choir_id', selectedChoirId.value)
    formData.append('performer_details', performerDetails.value)
    formData.append('release_to_public_domain', releaseConsent.value ? 'true' : 'false')
    formData.append('audio_file', audioFile.value)
    await api.post('/submissions/recordings', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    notice.value = 'Recording uploaded for review.'
    showUploadForm.value = false
    performerDetails.value = ''
    releaseConsent.value = false
    audioFile.value = null
    await Promise.all([loadHymn(), loadDashboard()])
  } catch (error) {
    errorMsg.value = error?.response?.data?.detail || 'Could not upload recording.'
  } finally {
    uploading.value = false
  }
}

watch(
  () => route.params.id,
  async () => {
    await Promise.all([loadHymn(), loadDashboard()])
  },
)

onMounted(async () => {
  await Promise.all([loadHymn(), loadDashboard()])
})
</script>

<template>
  <div v-if="loading" class="empty-state-card">
    <h1>Opening the hymn…</h1>
  </div>

  <div v-else-if="hymn" class="page-stack">
    <section class="section-panel section-panel--split">
      <div>
        <p class="eyebrow">{{ hymn.hymnal.name }} · {{ hymn.display_number }}</p>
        <h1>{{ hymn.name }}</h1>
        <p class="lede" v-if="hymn.tune">Tune: {{ hymn.tune.tune_name }}</p>
        <div class="chip-row mt-4">
          <span class="status-pill" :class="`status-pill--${hymn.recording_status}`">{{ hymn.recording_status }}</span>
          <span class="chip chip--muted">{{ hymn.approved_recording_count }} approved</span>
          <span class="chip chip--muted">{{ hymn.pending_recording_count }} pending</span>
          <span class="chip chip--muted" v-if="hymn.active_claim_count">{{ hymn.active_claim_count }} active claim(s)</span>
        </div>
        <div v-if="notice" class="message message--success">{{ notice }}</div>
        <div v-if="errorMsg" class="message message--error">{{ errorMsg }}</div>
      </div>

      <aside class="callout-card">
        <p class="eyebrow">Contribute</p>
        <h2>Help record this hymn</h2>
        <p class="lede">
          Claim the hymn to signal intent, or upload a finished recording with public-domain consent.
        </p>
        <button class="button button--primary" type="button" :disabled="claiming || !hymn.can_claim" @click="claimHymn">
          {{ hymn.can_claim ? (claiming ? 'Claiming…' : 'Claim this hymn') : 'Already claimed' }}
        </button>
        <button class="button button--ghost" type="button" @click="showUploadForm = !showUploadForm">
          {{ showUploadForm ? 'Hide upload form' : 'Upload a recording' }}
        </button>
        <p v-if="!canUpload" class="detail-note">
          Uploads are currently unavailable for this hymn’s copyright status or until you sign in.
        </p>

        <form v-if="showUploadForm" class="stack-form" @submit.prevent="uploadRecording">
          <label class="field">
            <span>Choir</span>
            <select v-model="selectedChoirId">
              <option value="">No choir listed</option>
              <option
                v-for="choir in dashboard?.choirs || []"
                :key="choir.uuid"
                :value="choir.uuid"
              >
                {{ choir.choir_name }}
              </option>
            </select>
          </label>

          <label class="field">
            <span>Performer details</span>
            <textarea
              v-model="performerDetails"
              rows="3"
              placeholder="Choir, parish, organist, or soloist details"
            ></textarea>
          </label>

          <label class="field">
            <span>Audio file</span>
            <input type="file" accept="audio/*" @change="audioFile = $event.target.files?.[0] || null" />
          </label>

          <label class="checkbox checkbox--block">
            <input v-model="releaseConsent" type="checkbox" />
            <span>I consent to release this uploaded recording into the public domain.</span>
          </label>

          <button class="button button--primary" type="submit" :disabled="uploading || !canUpload">
            {{ uploading ? 'Uploading…' : 'Submit recording' }}
          </button>
        </form>
      </aside>
    </section>

    <section v-if="hymn.score" class="section-panel">
      <div class="section-heading">
        <div>
          <p class="eyebrow">Score</p>
          <h2>Reference score or scan</h2>
        </div>
      </div>
      <div class="score-card">
        <img v-if="!isPdf" :src="scoreUrl" :alt="`Score for ${hymn.name}`" />
        <embed v-else :src="scoreUrl" type="application/pdf" class="score-card__pdf" />
      </div>
    </section>

    <section class="section-panel" v-if="hymn.organ_music || hymn.recordings?.length">
      <div class="section-heading">
        <div>
          <p class="eyebrow">Audio</p>
          <h2>Listen and compare</h2>
        </div>
      </div>

      <article v-if="hymn.organ_music" class="audio-card">
        <div>
          <p class="eyebrow">Imported reference</p>
          <h3>Organ accompaniment</h3>
        </div>
        <audio controls class="audio-card__player">
          <source :src="organUrl" type="audio/mpeg" />
        </audio>
      </article>

      <article
        v-for="recording in hymn.recordings"
        :key="recording.uuid"
        class="audio-card"
      >
        <div>
          <p class="eyebrow">Community recording</p>
          <h3>{{ recording.choir?.choir_name || recording.user?.email || 'Submitted recording' }}</h3>
          <p class="stack-item__copy" v-if="recording.performer_details">{{ recording.performer_details }}</p>
          <p class="stack-item__meta" v-if="authState.user?.is_admin || recording.is_mine">
            Status: {{ recording.status }}
          </p>
          <p class="stack-item__meta" v-if="recording.internal_notes">{{ recording.internal_notes }}</p>
        </div>
        <audio controls class="audio-card__player">
          <source :src="buildMediaUrl(recording.audio_file)" type="audio/mpeg" />
        </audio>
      </article>
    </section>

    <section v-if="hymn.raw_lyrics" class="section-panel">
      <div class="section-heading">
        <div>
          <p class="eyebrow">Text</p>
          <h2>Lyrics</h2>
        </div>
      </div>
      <div class="lyrics-grid">
        <article v-for="verse in hymn.verses" :key="verse.uuid" class="verse-card">
          <p class="eyebrow">Verse {{ verse.number }}</p>
          <div class="verse-card__lines">
            <p v-for="line in verse.lines" :key="line.uuid">{{ line.text }}</p>
          </div>
        </article>
      </div>
    </section>

    <section class="section-panel section-panel--split">
      <div class="metadata-card">
        <p class="eyebrow">Rights</p>
        <h2>Copyright status</h2>
        <div class="chip-row">
          <span class="chip chip--muted">Text: {{ hymn.text_copyrighted ? 'Copyrighted' : 'Public domain' }}</span>
          <span class="chip chip--muted">Music: {{ hymn.music_copyrighted ? 'Copyrighted' : 'Public domain' }}</span>
        </div>
      </div>
      <div class="metadata-card">
        <p class="eyebrow">Source metadata</p>
        <h2>Imported details</h2>
        <dl class="metadata-list">
          <template v-for="[label, value] in Object.entries(hymn.text_information || {})" :key="`text-${label}`">
            <dt>{{ label }}</dt>
            <dd>{{ value }}</dd>
          </template>
          <template v-for="[label, value] in Object.entries(hymn.tune_information || {})" :key="`tune-${label}`">
            <dt>{{ label }}</dt>
            <dd>{{ value }}</dd>
          </template>
        </dl>
      </div>
    </section>
  </div>
</template>
