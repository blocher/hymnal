<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import api from '../services/api'

const STORAGE_KEY = 'hymnal-explore-active-tab'

const hymnals = ref([])
const hymns = ref([])
const activeHymnalId = ref(null)
const searchQuery = ref('')
const loading = ref(true)

function getStoredHymnalId() {
  try {
    return localStorage.getItem(STORAGE_KEY)
  } catch {
    return null
  }
}

function setStoredHymnalId(id) {
  try {
    if (id) {
      localStorage.setItem(STORAGE_KEY, id)
    } else {
      localStorage.removeItem(STORAGE_KEY)
    }
  } catch {
    // ignore
  }
}

onMounted(async () => {
  try {
    const [hymnalsRes, hymnsRes] = await Promise.all([
      api.get('/core/hymnals'),
      api.get('/core/hymns')
    ])
    hymnals.value = hymnalsRes.data
    hymns.value = hymnsRes.data
    if (hymnals.value.length > 0) {
      const stored = getStoredHymnalId()
      const validStored = stored && hymnals.value.some((h) => h.uuid === stored)
      activeHymnalId.value = validStored ? stored : hymnals.value[0].uuid
    }
  } catch (error) {
    console.error('Failed to load data:', error)
  } finally {
    loading.value = false
  }
})

watch(activeHymnalId, (id) => {
  if (!id && hymnals.value.length > 0) {
    activeHymnalId.value = hymnals.value[0].uuid
  } else if (id) {
    setStoredHymnalId(id)
  }
})

const filteredHymns = computed(() => {
  let list = hymns.value
  if (activeHymnalId.value) {
    list = list.filter((h) => h.hymnal.uuid === activeHymnalId.value)
  }
  const q = searchQuery.value?.trim().toLowerCase()
  if (q) {
    list = list.filter(
      (h) =>
        h.name.toLowerCase().includes(q) ||
        (h.tune?.tune_name?.toLowerCase().includes(q) ?? false) ||
        h.verses?.some((v) =>
          v.lines?.some((l) => l.text?.toLowerCase().includes(q))
        )
    )
  }
  return list
})

function hasCopyrightIssue(hymn) {
  return hymn.text_copyrighted || hymn.music_copyrighted
}
</script>

<template>
  <div class="space-y-8 animate-in fade-in duration-500">
    <div class="text-center max-w-2xl mx-auto space-y-4">
      <h1 class="text-4xl font-extrabold tracking-tight text-black">
        Explore the Archive
      </h1>
      <p class="text-lg text-stone-600">
        Browse crowdsourced recordings from the Hymnal 1982 and 1940.
      </p>
    </div>

    <div class="max-w-xl mx-auto">
      <div class="relative group">
        <div class="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
          <svg
            class="h-5 w-5 text-stone-400 group-focus-within:text-orange-500 transition-colors"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
          >
            <path
              stroke-linecap="round"
              stroke-linejoin="round"
              stroke-width="2"
              d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"
            />
          </svg>
        </div>
        <input
          v-model="searchQuery"
          type="text"
          class="block w-full pl-10 pr-3 py-3 border border-stone-200 rounded-xl leading-5 bg-white placeholder-stone-400 focus:outline-none focus:ring-2 focus:ring-orange-500 focus:border-orange-500 sm:text-lg transition-shadow shadow-sm"
          placeholder="Search by title, tune, or lyrics..."
        />
      </div>
    </div>

    <div v-if="loading" class="flex justify-center py-12">
      <div class="animate-spin rounded-full h-12 w-12 border-b-2 border-orange-600"></div>
    </div>

    <template v-else>
      <div
        class="flex flex-wrap gap-2 border-b border-stone-200 pb-4"
        role="tablist"
      >
        <button
          v-for="hymnal in hymnals"
          :key="hymnal.uuid"
          type="button"
          role="tab"
          :aria-selected="activeHymnalId === hymnal.uuid"
          :class="[
            'inline-flex items-center gap-2 px-4 py-2 rounded-lg font-medium transition-colors',
            activeHymnalId === hymnal.uuid
              ? 'bg-orange-500 text-white shadow-sm'
              : 'bg-white text-stone-600 hover:bg-stone-100 border border-stone-200'
          ]"
          @click="activeHymnalId = hymnal.uuid"
        >
          {{ hymnal.name }}
          <span
            v-if="hymnal.has_copyright_issues"
            class="inline-flex items-center"
            title="Some hymns in this hymnal have copyright restrictions"
          >
            <svg
              class="h-4 w-4"
              :class="activeHymnalId === hymnal.uuid ? 'text-amber-200' : 'text-amber-600'"
              fill="currentColor"
              viewBox="0 0 20 20"
            >
              <path
                fill-rule="evenodd"
                d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z"
                clip-rule="evenodd"
              />
            </svg>
          </span>
        </button>
      </div>

      <div class="bg-white rounded-xl border border-stone-200 shadow-sm overflow-hidden">
        <div v-if="filteredHymns.length === 0" class="py-12 text-center text-stone-500">
          No hymns found. Try another search.
        </div>
        <ul v-else class="divide-y divide-stone-100">
          <li v-for="hymn in filteredHymns" :key="hymn.uuid">
            <router-link
              :to="'/hymn/' + hymn.uuid"
              class="flex items-center gap-4 px-4 py-3 hover:bg-stone-50 transition-colors group"
            >
              <span class="w-16 shrink-0 text-sm font-semibold text-stone-700 tabular-nums">
                {{ hymn.service_music ? 'S' : '' }}{{ hymn.number }}
              </span>
              <span class="flex-1 min-w-0 font-medium text-black group-hover:text-orange-600 transition-colors truncate">
                {{ hymn.name }}
              </span>
              <span
                v-if="hymn.tune"
                class="hidden sm:block shrink-0 text-sm text-stone-500 truncate max-w-48"
              >
                {{ hymn.tune.tune_name }}
              </span>
              <span
                v-if="hasCopyrightIssue(hymn)"
                class="shrink-0 inline-flex"
                title="Copyrighted text or music"
              >
                <svg
                  class="h-4 w-4 text-amber-600"
                  fill="currentColor"
                  viewBox="0 0 20 20"
                >
                  <path
                    fill-rule="evenodd"
                    d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z"
                    clip-rule="evenodd"
                  />
                </svg>
              </span>
            </router-link>
          </li>
        </ul>
      </div>
    </template>
  </div>
</template>
