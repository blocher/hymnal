<script setup>
import { ref, onMounted } from 'vue'

const hymns = ref([])
const searchQuery = ref('')
const loading = ref(true)

onMounted(async () => {
  // Mock data for UI preview
  hymns.value = [
    { uuid: '1', name: 'Holy, Holy, Holy', number: 362, hymnal: { name: 'The Hymnal 1982' } },
    { uuid: '2', name: 'Amazing Grace', number: 671, hymnal: { name: 'The Hymnal 1982' } },
    { uuid: '3', name: 'Be Thou My Vision', number: 488, hymnal: { name: 'The Hymnal 1982' } }
  ]
  loading.value = false
})
</script>

<template>
  <div class="space-y-8 animate-in fade-in duration-500">
    <div class="text-center max-w-2xl mx-auto space-y-4">
      <h1 class="text-4xl font-extrabold tracking-tight text-stone-900">Explore the Archive</h1>
      <p class="text-lg text-stone-600">
        Browse crowdsourced recordings from the Hymnal 1982 and 1940.
      </p>
    </div>

    <div class="max-w-xl mx-auto">
      <div class="relative group">
        <div class="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
          <svg class="h-5 w-5 text-stone-400 group-focus-within:text-orange-500 transition-colors" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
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

    <div v-else class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      <div v-if="hymns.length === 0" class="col-span-full text-center py-12 text-stone-500">
        No hymns found. Try another search.
      </div>
      <router-link
        v-for="hymn in hymns"
        :key="hymn.uuid"
        :to="'/hymn/' + hymn.uuid"
        class="group bg-white rounded-2xl p-6 border border-stone-100 shadow-sm hover:shadow-xl hover:-translate-y-1 transition-all duration-300 relative overflow-hidden"
      >
        <div class="absolute top-0 left-0 w-1 h-full bg-orange-500 opacity-0 group-hover:opacity-100 transition-opacity"></div>
        <div class="flex justify-between items-start mb-4">
          <span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-stone-100 text-stone-800">
            {{ hymn.hymnal.name }}
          </span>
          <span class="text-sm font-semibold text-stone-500">#{{ hymn.number }}</span>
        </div>
        <h3 class="text-xl font-bold text-stone-900 group-hover:text-orange-600 transition-colors line-clamp-2">
          {{ hymn.name }}
        </h3>
      </router-link>
    </div>
  </div>
</template>
