<script setup>
import { computed } from 'vue'

const props = defineProps({
  label: {
    type: String,
    required: true,
  },
  count: {
    type: Number,
    required: true,
  },
  total: {
    type: Number,
    required: true,
  },
  tone: {
    type: String,
    default: 'ink',
  },
})

const width = computed(() => `${props.total > 0 ? Math.round((props.count / props.total) * 100) : 0}%`)
</script>

<template>
  <div class="progress-meter">
    <div class="progress-meter__header">
      <span>{{ label }}</span>
      <span>{{ count }} / {{ total }}</span>
    </div>
    <div class="progress-meter__track">
      <div class="progress-meter__fill" :class="`progress-meter__fill--${tone}`" :style="{ width }"></div>
    </div>
  </div>
</template>
