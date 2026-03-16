<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import LibraryFilters from '../components/LibraryFilters.vue'
import api from '../services/api'

const route = useRoute()
const router = useRouter()

const loading = ref(true)
const hymnals = ref([])
const library = ref({ items: [], pagination: { total: 0, page: 1, page_size: 24 } })
const searchDraft = ref(route.query.q || '')
const mobileFiltersOpen = ref(false)

const filters = computed(() => ({
  q: route.query.q || '',
  hymnal: route.query.hymnal || '',
  recording_status: route.query.recording_status || '',
  copyright_status: route.query.copyright_status || '',
  service_music: route.query.service_music || '',
  has_score: route.query.has_score || '',
  has_organ: route.query.has_organ || '',
  has_lyrics: route.query.has_lyrics || '',
  sort: route.query.sort || 'default',
  page: route.query.page || '1',
}))

const chipLabels = computed(() => {
  const items = []
  const hymnal = hymnals.value.find((item) => item.uuid === filters.value.hymnal)
  if (hymnal) items.push({ key: 'hymnal', label: hymnal.name })
  if (filters.value.recording_status) items.push({ key: 'recording_status', label: `Status: ${filters.value.recording_status.replace('_', ' ')}` })
  if (filters.value.copyright_status) items.push({ key: 'copyright_status', label: `Rights: ${filters.value.copyright_status.replaceAll('_', ' ')}` })
  if (filters.value.service_music) items.push({ key: 'service_music', label: 'Service music only' })
  if (filters.value.has_score) items.push({ key: 'has_score', label: 'Has score' })
  if (filters.value.has_organ) items.push({ key: 'has_organ', label: 'Has organ reference' })
  if (filters.value.has_lyrics) items.push({ key: 'has_lyrics', label: 'Has lyrics' })
  if (filters.value.sort && filters.value.sort !== 'default') items.push({ key: 'sort', label: `Sort: ${filters.value.sort.replace('_', ' ')}` })
  return items
})

async function fetchLibrary() {
  loading.value = true
  try {
    const [hymnalsResponse, libraryResponse] = await Promise.all([
      api.get('/core/hymnals'),
      api.get('/core/library', { params: filters.value }),
    ])
    hymnals.value = hymnalsResponse.data
    library.value = libraryResponse.data
  } catch (error) {
    console.error('Failed to load library', error)
  } finally {
    loading.value = false
  }
}

function replaceQuery(patch) {
  const nextQuery = { ...route.query, ...patch }
  Object.keys(nextQuery).forEach((key) => {
    if (!nextQuery[key]) delete nextQuery[key]
  })
  router.replace({ query: nextQuery })
}

function updateFilter({ key, value }) {
  replaceQuery({ [key]: value, page: '1' })
}

function removeFilter(key) {
  replaceQuery({ [key]: '', page: '1' })
}

function clearAll() {
  router.replace({ query: {} })
}

function submitSearch() {
  replaceQuery({ q: searchDraft.value.trim(), page: '1' })
}

function goToPage(page) {
  replaceQuery({ page: String(page) })
}

watch(
  () => route.query,
  () => {
    searchDraft.value = route.query.q || ''
    fetchLibrary()
  },
  { immediate: true },
)

onMounted(async () => {
  if (!hymnals.value.length) {
    await fetchLibrary()
  }
})
</script>

<template>
  <div class="page-stack">
    <section class="section-panel">
      <div class="section-heading">
        <div>
          <p class="eyebrow">Explorer</p>
          <h1>Browse the library</h1>
        </div>
        <button class="button button--ghost lg:hidden" type="button" @click="mobileFiltersOpen = true">
          Filters
        </button>
      </div>

      <form class="search-shell" @submit.prevent="submitSearch">
        <input
          v-model="searchDraft"
          class="search-shell__input"
          type="search"
          placeholder="Search titles, tune names, or lyrics"
        />
        <button class="button button--primary" type="submit">Search</button>
      </form>

      <div class="explorer-layout">
        <aside class="hidden lg:block">
          <LibraryFilters
            :filters="filters"
            :hymnals="hymnals"
            @update-filter="updateFilter"
            @clear="clearAll"
          />
        </aside>

        <div class="explorer-results">
          <div class="result-toolbar">
            <div>
              <p class="eyebrow">Results</p>
              <h2>{{ library.pagination.total }} hymns found</h2>
            </div>
            <div class="chip-row" v-if="chipLabels.length">
              <button
                v-for="chip in chipLabels"
                :key="chip.key"
                type="button"
                class="chip"
                @click="removeFilter(chip.key)"
              >
                {{ chip.label }}
              </button>
            </div>
          </div>

          <div v-if="loading" class="empty-state-card">
            <h2>Searching the library…</h2>
          </div>

          <div v-else-if="!library.items.length" class="empty-state-card">
            <h2>No hymns matched this combination.</h2>
            <p>Try removing a few filters or broadening the search phrase.</p>
            <button class="button button--ghost" type="button" @click="clearAll">Clear all filters</button>
          </div>

          <div v-else class="stack-list">
            <RouterLink
              v-for="hymn in library.items"
              :key="hymn.uuid"
              :to="`/hymns/${hymn.uuid}`"
              class="stack-item stack-item--library"
            >
              <div class="stack-item__body">
                <div class="stack-item__heading">
                  <p class="stack-item__meta">{{ hymn.hymnal.name }} · {{ hymn.display_number }}</p>
                  <h3>{{ hymn.name }}</h3>
                </div>
                <p class="stack-item__copy">
                  <span v-if="hymn.tune">Tune: {{ hymn.tune.tune_name }}</span>
                  <span v-else>No tune metadata yet</span>
                </p>
                <div class="chip-row">
                  <span class="chip chip--muted" v-if="hymn.has_score">Score</span>
                  <span class="chip chip--muted" v-if="hymn.has_organ">Organ reference</span>
                  <span class="chip chip--muted" v-if="hymn.has_lyrics">Lyrics</span>
                  <span class="chip chip--muted" v-if="hymn.active_claim_count">{{ hymn.active_claim_count }} claim(s)</span>
                </div>
              </div>
              <div class="stack-item__aside">
                <span class="status-pill" :class="`status-pill--${hymn.recording_status}`">
                  {{ hymn.recording_status }}
                </span>
                <p class="stack-item__count">
                  {{ hymn.approved_recording_count }} approved · {{ hymn.pending_recording_count }} pending
                </p>
              </div>
            </RouterLink>
          </div>

          <div class="pager" v-if="library.pagination.total > library.pagination.page_size">
            <button
              class="button button--ghost"
              type="button"
              :disabled="Number(filters.page) <= 1"
              @click="goToPage(Number(filters.page) - 1)"
            >
              Previous
            </button>
            <p>Page {{ library.pagination.page }}</p>
            <button
              class="button button--ghost"
              type="button"
              :disabled="library.pagination.page * library.pagination.page_size >= library.pagination.total"
              @click="goToPage(Number(filters.page) + 1)"
            >
              Next
            </button>
          </div>
        </div>
      </div>
    </section>

    <div v-if="mobileFiltersOpen" class="drawer-shell lg:hidden">
      <div class="drawer-shell__backdrop" @click="mobileFiltersOpen = false"></div>
      <div class="drawer-shell__panel">
        <LibraryFilters
          mobile
          :filters="filters"
          :hymnals="hymnals"
          @update-filter="updateFilter"
          @clear="clearAll"
          @close="mobileFiltersOpen = false"
        />
      </div>
    </div>
  </div>
</template>
