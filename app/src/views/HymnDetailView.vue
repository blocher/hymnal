<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const hymn = ref(null)
const loading = ref(true)

onMounted(async () => {
  // Mock data for preview
  hymn.value = {
    uuid: '1',
    name: 'Holy, Holy, Holy',
    number: 362,
    hymnal: { name: 'The Hymnal 1982' },
    tune: { tune_name: 'Nicaea' },
    verses: [
      { uuid: 'v1', number: 1, lines: [{ uuid: 'l1', text: 'Holy, holy, holy! Lord God Almighty!' }, { uuid: 'l2', text: 'Early in the morning our song shall rise to thee:' }] },
      { uuid: 'v2', number: 2, lines: [{ uuid: 'l3', text: 'Holy, holy, holy! All the saints adore thee,' }, { uuid: 'l4', text: 'Casting down their golden crowns around the glassy sea;' }] }
    ]
  }
  loading.value = false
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
        <h1 class="text-3xl md:text-5xl font-extrabold text-stone-900 mb-4">{{ hymn.name }}</h1>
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
        <section class="lg:col-span-2 bg-white rounded-2xl p-6 md:p-8 shadow-sm border border-stone-100 relative overflow-hidden">
          <div class="absolute top-0 left-0 w-1 h-full bg-orange-500"></div>
          <h2 class="text-2xl font-bold text-stone-900 mb-6">Lyrics</h2>
          <div class="space-y-6 text-lg text-stone-800 leading-relaxed font-serif">
            <div v-for="verse in hymn.verses" :key="verse.uuid" class="flex gap-4">
              <span class="font-bold text-stone-400 select-none">{{ verse.number }}.</span>
              <div class="flex flex-col">
                <div v-for="line in verse.lines" :key="line.uuid">{{ line.text }}</div>
              </div>
            </div>
          </div>
        </section>

        <aside class="space-y-6">
          <div class="bg-white rounded-2xl p-6 shadow-sm border border-stone-100">
            <h3 class="text-lg font-bold text-stone-900 mb-4">Contribute</h3>
            <button class="w-full bg-orange-600 hover:bg-orange-700 text-white font-medium py-3 px-4 rounded-xl transition-colors mb-3 shadow-sm">
              Claim this Hymn
            </button>
            <button class="w-full bg-stone-100 hover:bg-stone-200 text-stone-900 font-medium py-3 px-4 rounded-xl transition-colors">
              Upload Recording
            </button>
          </div>

          <div v-if="hymn.organ_music" class="bg-white rounded-2xl p-6 shadow-sm border border-stone-100">
            <h3 class="text-lg font-bold text-stone-900 mb-4 text-orange-600">Organ Reference</h3>
            <audio controls class="w-full">
              <source :src="hymn.organ_music" type="audio/mpeg">
            </audio>
          </div>
        </aside>
      </div>
    </div>
  </div>
</template>
