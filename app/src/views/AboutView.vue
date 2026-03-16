<script setup>
import { onMounted, ref } from 'vue'
import api from '../services/api'

const sections = ref([])
const loading = ref(true)

onMounted(async () => {
  try {
    const response = await api.get('/core/about')
    sections.value = response.data
  } catch (error) {
    console.error('Failed to load about content', error)
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <div class="page-stack">
    <section class="section-panel">
      <p class="eyebrow">About</p>
      <h1>Why this library exists</h1>
      <div v-if="loading" class="empty-state-card">
        <h2>Loading about content…</h2>
      </div>
      <div v-else-if="!sections.length" class="empty-state-card">
        <h2>About content is still being curated.</h2>
        <p>Staff can publish mission and FAQ copy from the studio workspace.</p>
      </div>
      <div v-else class="rich-copy">
        <article v-for="section in sections" :key="section.uuid" v-html="section.content"></article>
      </div>
    </section>
  </div>
</template>
