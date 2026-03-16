<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { RouterLink, useRoute } from 'vue-router'
import api from '../services/api'

const route = useRoute()

const section = computed(() => route.params.section || 'moderation')
const loading = ref(true)
const errorMsg = ref('')
const successMsg = ref('')

const recordings = ref([])
const hymns = ref([])
const hymnQuery = ref('')
const selectedHymn = ref(null)
const selectedHymnForm = ref({})
const settingsForm = ref(null)
const aboutItems = ref([])
const faqItems = ref([])
const newAbout = ref({ content: '', order: 0 })
const newFaq = ref({ category: 'General', question: '', answer: '', order: 0 })
const choirs = ref([])
const importRuns = ref([])
const users = ref([])
const userQuery = ref('')

const studioLinks = [
  { to: '/studio/moderation', label: 'Moderation', key: 'moderation' },
  { to: '/studio/catalog', label: 'Catalog', key: 'catalog' },
  { to: '/studio/content', label: 'Content', key: 'content' },
  { to: '/studio/choirs', label: 'Choirs', key: 'choirs' },
  { to: '/studio/imports', label: 'Imports', key: 'imports' },
  { to: '/studio/users', label: 'Users', key: 'users' },
]

const moderationQueue = computed(() => recordings.value.filter((recording) => recording.status === 'Pending'))

async function fetchSection() {
  loading.value = true
  errorMsg.value = ''
  successMsg.value = ''
  try {
    if (section.value === 'moderation') {
      const response = await api.get('/submissions/recordings')
      recordings.value = response.data
    } else if (section.value === 'catalog') {
      const response = await api.get('/core/staff/hymns', {
        params: hymnQuery.value ? { q: hymnQuery.value } : {},
      })
      hymns.value = response.data
      if (!selectedHymn.value && hymns.value.length) {
        chooseHymn(hymns.value[0])
      }
    } else if (section.value === 'content') {
      const [settingsResponse, aboutResponse, faqResponse] = await Promise.all([
        api.get('/core/staff/settings'),
        api.get('/core/staff/about'),
        api.get('/core/staff/faq'),
      ])
      settingsForm.value = settingsResponse.data
      aboutItems.value = aboutResponse.data
      faqItems.value = faqResponse.data
    } else if (section.value === 'choirs') {
      const response = await api.get('/submissions/choirs')
      choirs.value = response.data
    } else if (section.value === 'imports') {
      const response = await api.get('/importers/runs')
      importRuns.value = response.data
    } else if (section.value === 'users') {
      const response = await api.get('/users/staff/users', {
        params: userQuery.value ? { q: userQuery.value } : {},
      })
      users.value = response.data
    }
  } catch (error) {
    errorMsg.value = error?.response?.data?.detail || 'Studio data failed to load.'
  } finally {
    loading.value = false
  }
}

function chooseHymn(hymn) {
  selectedHymn.value = hymn
  selectedHymnForm.value = {
    name: hymn.name,
    number: hymn.number,
    service_music: hymn.service_music,
    source_url: hymn.source_url,
    raw_lyrics: hymn.raw_lyrics,
    text_copyrighted: hymn.text_copyrighted,
    music_copyrighted: hymn.music_copyrighted,
  }
}

async function moderate(recording, status) {
  try {
    const response = await api.post(`/submissions/recordings/${recording.uuid}/moderate`, {
      status,
      internal_notes: recording.internal_notes || '',
    })
    successMsg.value = `Recording ${status.toLowerCase()}.`
    const index = recordings.value.findIndex((item) => item.uuid === recording.uuid)
    if (index >= 0) recordings.value[index] = response.data.recording
  } catch (error) {
    errorMsg.value = error?.response?.data?.detail || 'Could not moderate recording.'
  }
}

async function saveHymn() {
  try {
    const response = await api.patch(`/core/staff/hymns/${selectedHymn.value.uuid}`, selectedHymnForm.value)
    successMsg.value = 'Hymn updated.'
    chooseHymn(response.data)
    await fetchSection()
  } catch (error) {
    errorMsg.value = error?.response?.data?.detail || 'Could not save hymn.'
  }
}

async function saveSettings() {
  try {
    await api.patch('/core/staff/settings', {
      site_name: settingsForm.value.site_name,
      hero_title: settingsForm.value.hero_title,
      hero_body: settingsForm.value.hero_body,
      allow_upload_public_domain: settingsForm.value.upload_policy.public_domain,
      allow_upload_text_copyrighted: settingsForm.value.upload_policy.text_copyrighted,
      allow_upload_music_copyrighted: settingsForm.value.upload_policy.music_copyrighted,
      allow_upload_both_copyrighted: settingsForm.value.upload_policy.both_copyrighted,
      choir_map_latitude: settingsForm.value.choir_map.latitude,
      choir_map_longitude: settingsForm.value.choir_map.longitude,
      choir_map_zoom: settingsForm.value.choir_map.zoom,
    })
    successMsg.value = 'Settings updated.'
  } catch (error) {
    errorMsg.value = error?.response?.data?.detail || 'Could not save settings.'
  }
}

async function createAboutItem() {
  try {
    await api.post('/core/staff/about', newAbout.value)
    newAbout.value = { content: '', order: 0 }
    await fetchSection()
  } catch (error) {
    errorMsg.value = error?.response?.data?.detail || 'Could not create about item.'
  }
}

async function saveAboutItem(item) {
  try {
    await api.patch(`/core/staff/about/${item.uuid}`, item)
    successMsg.value = 'About content updated.'
  } catch (error) {
    errorMsg.value = error?.response?.data?.detail || 'Could not update about item.'
  }
}

async function createFaqItem() {
  try {
    await api.post('/core/staff/faq', newFaq.value)
    newFaq.value = { category: 'General', question: '', answer: '', order: 0 }
    await fetchSection()
  } catch (error) {
    errorMsg.value = error?.response?.data?.detail || 'Could not create FAQ item.'
  }
}

async function saveFaqItem(item) {
  try {
    await api.patch(`/core/staff/faq/${item.uuid}`, item)
    successMsg.value = 'FAQ updated.'
  } catch (error) {
    errorMsg.value = error?.response?.data?.detail || 'Could not update FAQ item.'
  }
}

async function toggleAdmin(user) {
  try {
    const response = await api.patch(`/users/staff/users/${user.uuid}`, {
      is_admin: !user.is_admin,
      is_staff: !user.is_admin || user.is_staff,
    })
    Object.assign(user, response.data)
  } catch (error) {
    errorMsg.value = error?.response?.data?.detail || 'Could not update user.'
  }
}

watch(section, fetchSection, { immediate: true })
</script>

<template>
  <div class="studio-shell">
    <aside class="studio-shell__sidebar">
      <p class="eyebrow">Staff workspace</p>
      <h1>Studio</h1>
      <nav class="studio-nav">
        <RouterLink v-for="link in studioLinks" :key="link.key" :to="link.to" class="studio-nav__link">
          {{ link.label }}
        </RouterLink>
      </nav>
    </aside>

    <section class="studio-shell__content">
      <div class="section-heading">
        <div>
          <p class="eyebrow">Current section</p>
          <h2>{{ section }}</h2>
        </div>
      </div>

      <div v-if="successMsg" class="message message--success">{{ successMsg }}</div>
      <div v-if="errorMsg" class="message message--error">{{ errorMsg }}</div>

      <div v-if="loading" class="empty-state-card">
        <h2>Loading studio data…</h2>
      </div>

      <template v-else-if="section === 'moderation'">
        <div class="stack-list">
          <article v-for="recording in moderationQueue" :key="recording.uuid" class="stack-item stack-item--library">
            <div class="stack-item__body">
              <p class="stack-item__meta">{{ recording.user?.email || 'Unknown submitter' }}</p>
              <h3>{{ recording.choir?.choir_name || 'Recording awaiting review' }}</h3>
              <textarea v-model="recording.internal_notes" class="studio-textarea" rows="3" placeholder="Internal review notes"></textarea>
            </div>
            <div class="stack-item__aside stack-item__aside--actions">
              <button class="button button--primary" type="button" @click="moderate(recording, 'Approved')">Approve</button>
              <button class="button button--ghost" type="button" @click="moderate(recording, 'Rejected')">Reject</button>
            </div>
          </article>
        </div>
      </template>

      <template v-else-if="section === 'catalog'">
        <div class="studio-grid">
          <div class="callout-card">
            <label class="field">
              <span>Search hymns</span>
              <input v-model="hymnQuery" type="search" @change="fetchSection" />
            </label>
            <div class="stack-list">
              <button
                v-for="hymn in hymns"
                :key="hymn.uuid"
                type="button"
                class="stack-item stack-item--button"
                @click="chooseHymn(hymn)"
              >
                <div>
                  <p class="stack-item__meta">{{ hymn.hymnal.name }} · {{ hymn.display_number }}</p>
                  <h3>{{ hymn.name }}</h3>
                </div>
              </button>
            </div>
          </div>

          <div class="callout-card" v-if="selectedHymn">
            <p class="eyebrow">Edit hymn</p>
            <h2>{{ selectedHymn.name }}</h2>
            <form class="stack-form" @submit.prevent="saveHymn">
              <label class="field">
                <span>Name</span>
                <input v-model="selectedHymnForm.name" type="text" />
              </label>
              <div class="field-grid">
                <label class="field">
                  <span>Number</span>
                  <input v-model.number="selectedHymnForm.number" type="number" />
                </label>
                <label class="checkbox checkbox--block">
                  <input v-model="selectedHymnForm.service_music" type="checkbox" />
                  <span>Service music</span>
                </label>
              </div>
              <label class="field">
                <span>Source URL</span>
                <input v-model="selectedHymnForm.source_url" type="url" />
              </label>
              <label class="field">
                <span>Raw lyrics</span>
                <textarea v-model="selectedHymnForm.raw_lyrics" rows="8"></textarea>
              </label>
              <div class="field-grid">
                <label class="checkbox checkbox--block">
                  <input v-model="selectedHymnForm.text_copyrighted" type="checkbox" />
                  <span>Text copyrighted</span>
                </label>
                <label class="checkbox checkbox--block">
                  <input v-model="selectedHymnForm.music_copyrighted" type="checkbox" />
                  <span>Music copyrighted</span>
                </label>
              </div>
              <button class="button button--primary" type="submit">Save hymn</button>
            </form>
          </div>
        </div>
      </template>

      <template v-else-if="section === 'content' && settingsForm">
        <div class="studio-grid">
          <div class="callout-card">
            <p class="eyebrow">Site settings</p>
            <h2>Homepage copy and upload policy</h2>
            <form class="stack-form" @submit.prevent="saveSettings">
              <label class="field">
                <span>Site name</span>
                <input v-model="settingsForm.site_name" type="text" />
              </label>
              <label class="field">
                <span>Hero title</span>
                <input v-model="settingsForm.hero_title" type="text" />
              </label>
              <label class="field">
                <span>Hero body</span>
                <textarea v-model="settingsForm.hero_body" rows="4"></textarea>
              </label>
              <div class="field-grid">
                <label class="checkbox checkbox--block"><input v-model="settingsForm.upload_policy.public_domain" type="checkbox" /><span>Public domain uploads allowed</span></label>
                <label class="checkbox checkbox--block"><input v-model="settingsForm.upload_policy.text_copyrighted" type="checkbox" /><span>Text copyrighted uploads allowed</span></label>
                <label class="checkbox checkbox--block"><input v-model="settingsForm.upload_policy.music_copyrighted" type="checkbox" /><span>Music copyrighted uploads allowed</span></label>
                <label class="checkbox checkbox--block"><input v-model="settingsForm.upload_policy.both_copyrighted" type="checkbox" /><span>Both copyrighted uploads allowed</span></label>
              </div>
              <div class="field-grid">
                <label class="field">
                  <span>Map latitude</span>
                  <input v-model.number="settingsForm.choir_map.latitude" type="number" step="0.0001" />
                </label>
                <label class="field">
                  <span>Map longitude</span>
                  <input v-model.number="settingsForm.choir_map.longitude" type="number" step="0.0001" />
                </label>
                <label class="field">
                  <span>Map zoom</span>
                  <input v-model.number="settingsForm.choir_map.zoom" type="number" step="0.1" />
                </label>
              </div>
              <button class="button button--primary" type="submit">Save settings</button>
            </form>
          </div>

          <div class="callout-card">
            <p class="eyebrow">About content</p>
            <h2>Public mission copy</h2>
            <form class="stack-form" @submit.prevent="createAboutItem">
              <textarea v-model="newAbout.content" rows="4" placeholder="New about section"></textarea>
              <input v-model.number="newAbout.order" type="number" />
              <button class="button button--ghost" type="submit">Add section</button>
            </form>
            <div class="stack-list">
              <article v-for="item in aboutItems" :key="item.uuid" class="stack-item">
                <div class="stack-form w-full">
                  <textarea v-model="item.content" rows="4"></textarea>
                  <input v-model.number="item.order" type="number" />
                  <button class="button button--primary" type="button" @click="saveAboutItem(item)">Save</button>
                </div>
              </article>
            </div>
          </div>
        </div>

        <div class="callout-card">
          <p class="eyebrow">FAQ content</p>
          <h2>Questions and answers</h2>
          <form class="stack-form" @submit.prevent="createFaqItem">
            <input v-model="newFaq.category" type="text" placeholder="Category" />
            <input v-model="newFaq.question" type="text" placeholder="Question" />
            <textarea v-model="newFaq.answer" rows="3" placeholder="Answer"></textarea>
            <input v-model.number="newFaq.order" type="number" />
            <button class="button button--ghost" type="submit">Add FAQ</button>
          </form>
          <div class="stack-list">
            <article v-for="item in faqItems" :key="item.uuid" class="stack-item">
              <div class="stack-form w-full">
                <input v-model="item.category" type="text" />
                <input v-model="item.question" type="text" />
                <textarea v-model="item.answer" rows="3"></textarea>
                <input v-model.number="item.order" type="number" />
                <button class="button button--primary" type="button" @click="saveFaqItem(item)">Save FAQ</button>
              </div>
            </article>
          </div>
        </div>
      </template>

      <template v-else-if="section === 'choirs'">
        <div class="stack-list">
          <article v-for="choir in choirs" :key="choir.uuid" class="stack-item">
            <div>
              <p class="stack-item__meta">{{ choir.city }}{{ choir.city && choir.state ? ', ' : '' }}{{ choir.state }}</p>
              <h3>{{ choir.choir_name }}</h3>
              <p class="stack-item__copy">{{ choir.description || 'No choir description.' }}</p>
            </div>
          </article>
        </div>
      </template>

      <template v-else-if="section === 'imports'">
        <div class="stack-list">
          <article v-for="run in importRuns" :key="run.uuid" class="stack-item">
            <div>
              <p class="stack-item__meta">{{ run.source }} · {{ run.hymnal_code }} · {{ run.status }}</p>
              <h3>Run summary</h3>
              <pre class="code-block">{{ JSON.stringify(run.summary, null, 2) }}</pre>
            </div>
          </article>
        </div>
      </template>

      <template v-else-if="section === 'users'">
        <div class="callout-card">
          <label class="field">
            <span>Search users</span>
            <input v-model="userQuery" type="search" @change="fetchSection" />
          </label>
          <div class="stack-list">
            <article v-for="user in users" :key="user.uuid" class="stack-item">
              <div>
                <p class="stack-item__meta">{{ user.first_name }} {{ user.last_name }}</p>
                <h3>{{ user.email }}</h3>
              </div>
              <button class="button button--ghost" type="button" @click="toggleAdmin(user)">
                {{ user.is_admin ? 'Remove admin' : 'Make admin' }}
              </button>
            </article>
          </div>
        </div>
      </template>
    </section>
  </div>
</template>
