<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import api from '../services/api'

const route = useRoute()
const hymn = ref(null)
const loading = ref(true)

const apiBase = import.meta.env.VITE_API_URL || 'http://localhost:8000/api'
const mediaBase = apiBase.replace(/\/api\/?$/, '')

function mediaUrl(path) {
  if (!path) return null
  if (path.startsWith('http://') || path.startsWith('https://')) return path
  return `${mediaBase}${path.startsWith('/') ? '' : '/'}${path}`
}

const hasLyrics = computed(() => {
  const verses = hymn.value?.verses ?? []
  return verses.some((v) => v.lines?.length > 0)
})

const scoreUrl = computed(() => {
  const path = hymn.value?.score
  return path ? mediaUrl(path) : null
})

const isScorePdf = computed(() => {
  const path = hymn.value?.score ?? ''
  return /\.pdf$/i.test(path)
})

const hasTextInfo = computed(() => {
  const info = hymn.value?.text_information
  return info && typeof info === 'object' && Object.keys(info).length > 0
})

const hasTuneInfo = computed(() => {
  const info = hymn.value?.tune_information
  return info && typeof info === 'object' && Object.keys(info).length > 0
})

const hasCopyrightInfo = computed(() => {
  const h = hymn.value
  if (!h) return false
  if (h.text_copyrighted || h.music_copyrighted) return true
  return !!getCopyrightText(h.text_information) || !!getCopyrightText(h.tune_information)
})

function formatInfoEntries(info) {
  if (!info || typeof info !== 'object') return []
  return Object.entries(info).filter(([, val]) => val != null && String(val).trim())
}

function getCopyrightText(info) {
  if (!info || typeof info !== 'object') return null
  const key = Object.keys(info).find((k) => k.toLowerCase() === 'copyright')
  return key ? info[key] : null
}

onMounted(async () => {
  try {
    const response = await api.get(`/core/hymns/${route.params.id}`)
    hymn.value = response.data
  } catch (error) {
    console.error('Failed to load hymn details:', error)
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <div class="animate-in fade-in duration-500">
    <div v-if="loading" class="flex justify-center py-12">
      <div class="animate-spin rounded-full h-12 w-12 border-b-2 border-orange-600"></div>
    </div>
    <div v-else-if="!hymn" class="text-center py-12 text-stone-500">Hymn not found</div>
    <div v-else class="space-y-8">
      <header class="pb-6 border-b border-stone-200">
        <h1 class="text-3xl md:text-5xl font-extrabold text-black mb-4">{{ hymn.name }}</h1>
        <div class="flex flex-wrap gap-2">
          <span class="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium bg-stone-100 text-stone-800 border border-stone-200 shadow-sm">
            {{ hymn.hymnal.name }} #{{ hymn.number }}
          </span>
          <span v-if="hymn.tune" class="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium bg-stone-100 text-stone-800 border border-stone-200 shadow-sm">
            Tune: {{ hymn.tune.tune_name }}
          </span>
        </div>
      </header>

      <div class="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div class="lg:col-span-2 space-y-6">
          <section
            v-if="hymn.score"
            class="bg-white rounded-2xl p-6 md:p-8 shadow-sm border border-stone-100 relative overflow-hidden"
          >
            <div class="absolute top-0 left-0 w-1 h-full bg-orange-500"></div>
            <h2 class="text-2xl font-bold text-black mb-6">Score</h2>
            <div class="rounded-lg overflow-hidden border border-stone-200 bg-stone-50">
              <img
                v-if="!isScorePdf"
                :src="scoreUrl"
                :alt="`Score for ${hymn.name}`"
                class="w-full h-auto"
              />
              <embed
                v-else
                :src="scoreUrl"
                type="application/pdf"
                class="w-full min-h-[600px]"
              />
            </div>
          </section>

          <section
            v-if="hasLyrics"
            class="bg-white rounded-2xl p-6 md:p-8 shadow-sm border border-stone-100 relative overflow-hidden"
          >
            <div class="absolute top-0 left-0 w-1 h-full bg-orange-500"></div>
            <h2 class="text-2xl font-bold text-black mb-6">Lyrics</h2>
            <div class="space-y-6 text-lg text-stone-900 leading-relaxed font-serif">
              <div v-for="verse in hymn.verses" :key="verse.uuid" class="flex gap-4">
                <span class="font-bold text-stone-600 select-none">{{ verse.number }}.</span>
                <div class="flex flex-col">
                  <div v-for="line in verse.lines" :key="line.uuid">{{ line.text }}</div>
                </div>
              </div>
            </div>
          </section>

          <section
            v-if="hasTextInfo"
            class="bg-white rounded-2xl p-6 md:p-8 shadow-sm border border-stone-100 relative overflow-hidden"
          >
            <div class="absolute top-0 left-0 w-1 h-full bg-orange-500"></div>
            <h2 class="text-2xl font-bold text-black mb-6">Text Information</h2>
            <dl class="space-y-3 text-stone-800">
              <div v-for="[label, value] in formatInfoEntries(hymn.text_information)" :key="label" class="flex flex-col sm:flex-row sm:gap-4">
                <dt class="font-semibold text-stone-700 shrink-0 sm:w-32">{{ label }}</dt>
                <dd class="text-stone-900">{{ value }}</dd>
              </div>
            </dl>
          </section>

          <section
            v-if="hasTuneInfo"
            class="bg-white rounded-2xl p-6 md:p-8 shadow-sm border border-stone-100 relative overflow-hidden"
          >
            <div class="absolute top-0 left-0 w-1 h-full bg-orange-500"></div>
            <h2 class="text-2xl font-bold text-black mb-6">Tune Information</h2>
            <dl class="space-y-3 text-stone-800">
              <div v-for="[label, value] in formatInfoEntries(hymn.tune_information)" :key="label" class="flex flex-col sm:flex-row sm:gap-4">
                <dt class="font-semibold text-stone-700 shrink-0 sm:w-32">{{ label }}</dt>
                <dd class="text-stone-900">{{ value }}</dd>
              </div>
            </dl>
          </section>

          <section
            v-if="hasCopyrightInfo"
            class="bg-white rounded-2xl p-6 md:p-8 shadow-sm border border-stone-100 relative overflow-hidden"
          >
            <div
              class="absolute top-0 left-0 w-1 h-full"
              :class="hymn.text_copyrighted || hymn.music_copyrighted ? 'bg-amber-500' : 'bg-stone-300'"
            ></div>
            <h2 class="text-2xl font-bold text-black mb-6">Copyright</h2>
            <div class="space-y-6 text-stone-800">
              <div v-if="hymn.text_copyrighted || getCopyrightText(hymn.text_information)" class="space-y-2">
                <h3 class="font-semibold text-black">Text</h3>
                <p v-if="hymn.text_copyrighted" class="text-amber-800 font-medium">
                  This hymn text is under copyright. Permission may be required for reproduction or public performance.
                </p>
                <p v-if="getCopyrightText(hymn.text_information)" class="text-stone-700">
                  {{ getCopyrightText(hymn.text_information) }}
                </p>
              </div>
              <div v-if="hymn.music_copyrighted || getCopyrightText(hymn.tune_information)" class="space-y-2">
                <h3 class="font-semibold text-black">Music</h3>
                <p v-if="hymn.music_copyrighted" class="text-amber-800 font-medium">
                  This tune/music is under copyright. Permission may be required for reproduction or public performance.
                </p>
                <p v-if="getCopyrightText(hymn.tune_information)" class="text-stone-700">
                  {{ getCopyrightText(hymn.tune_information) }}
                </p>
              </div>
              <div
                v-if="!hymn.text_copyrighted && !hymn.music_copyrighted"
                class="rounded-lg bg-stone-100 p-4 text-stone-700"
              >
                <p class="font-medium text-stone-900">Public domain</p>
                <p class="text-sm mt-1">The copyright information above indicates this material is in the public domain or otherwise freely usable for recordings.</p>
              </div>
            </div>
          </section>
        </div>

        <aside class="space-y-6">
          <div class="bg-white rounded-2xl p-6 shadow-sm border border-stone-100">
            <h3 class="text-lg font-bold text-black mb-4">Contribute</h3>
            <button class="w-full bg-orange-600 hover:bg-orange-700 text-white font-medium py-3 px-4 rounded-xl transition-colors mb-3 shadow-sm">
              Claim this Hymn
            </button>
            <button class="w-full bg-stone-100 hover:bg-stone-200 text-stone-900 font-medium py-3 px-4 rounded-xl transition-colors">
              Upload Recording
            </button>
          </div>

          <div v-if="hymn.organ_music" class="bg-white rounded-2xl p-6 shadow-sm border border-stone-100">
            <h3 class="text-lg font-bold text-orange-600 mb-4">Organ Reference</h3>
            <audio controls class="w-full">
              <source :src="mediaUrl(hymn.organ_music)" type="audio/mpeg">
            </audio>
          </div>
        </aside>
      </div>
    </div>
  </div>
</template>
