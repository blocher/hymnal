<script setup>
import { computed, onMounted, ref } from 'vue'
import api from '../services/api'

const faqs = ref([])
const loading = ref(true)

const groupedFaqs = computed(() =>
  faqs.value.reduce((accumulator, faq) => {
    if (!accumulator[faq.category]) accumulator[faq.category] = []
    accumulator[faq.category].push(faq)
    return accumulator
  }, {}),
)

onMounted(async () => {
  try {
    const response = await api.get('/core/faq')
    faqs.value = response.data
  } catch (error) {
    console.error('Failed to load FAQs', error)
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <div class="page-stack">
    <section class="section-panel">
      <p class="eyebrow">FAQ</p>
      <h1>Questions about submitting and listening</h1>

      <div v-if="loading" class="empty-state-card">
        <h2>Loading FAQs…</h2>
      </div>

      <div v-else-if="!faqs.length" class="empty-state-card">
        <h2>No FAQs published yet</h2>
        <p>Studio editors can add them as the public site fills out.</p>
      </div>

      <div v-else class="faq-groups">
        <section v-for="(items, category) in groupedFaqs" :key="category" class="faq-group">
          <h2>{{ category }}</h2>
          <article v-for="item in items" :key="item.uuid" class="faq-card">
            <h3>{{ item.question }}</h3>
            <p>{{ item.answer }}</p>
          </article>
        </section>
      </div>
    </section>
  </div>
</template>
