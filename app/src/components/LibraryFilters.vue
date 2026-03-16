<script setup>
const props = defineProps({
  hymnals: {
    type: Array,
    default: () => [],
  },
  filters: {
    type: Object,
    required: true,
  },
  mobile: {
    type: Boolean,
    default: false,
  },
})

const emit = defineEmits(['update-filter', 'clear', 'close'])

const recordingOptions = [
  { value: '', label: 'Any recording status' },
  { value: 'needed', label: 'Still needed' },
  { value: 'pending', label: 'Pending review' },
  { value: 'approved', label: 'Approved recordings' },
]

const copyrightOptions = [
  { value: '', label: 'Any copyright status' },
  { value: 'public_domain', label: 'Public domain' },
  { value: 'text_copyrighted', label: 'Text copyrighted' },
  { value: 'music_copyrighted', label: 'Music copyrighted' },
  { value: 'both_copyrighted', label: 'Both copyrighted' },
]

const sortOptions = [
  { value: 'default', label: 'Service music, then number' },
  { value: 'title_asc', label: 'Title A–Z' },
  { value: 'title_desc', label: 'Title Z–A' },
  { value: 'most_recorded', label: 'Most recorded' },
]

function updateFilter(key, value) {
  emit('update-filter', { key, value })
}
</script>

<template>
  <div class="filter-card" :class="{ 'filter-card--mobile': mobile }">
    <div class="filter-card__header">
      <div>
        <p class="filter-card__eyebrow">Explorer filters</p>
        <h3 class="filter-card__title">Refine the library</h3>
      </div>
      <button v-if="mobile" class="button button--ghost" type="button" @click="$emit('close')">
        Done
      </button>
    </div>

    <label class="field">
      <span>Hymnal</span>
      <select :value="filters.hymnal" @change="updateFilter('hymnal', $event.target.value)">
        <option value="">All hymnals</option>
        <option v-for="hymnal in hymnals" :key="hymnal.uuid" :value="hymnal.uuid">
          {{ hymnal.name }}
        </option>
      </select>
    </label>

    <label class="field">
      <span>Recording status</span>
      <select :value="filters.recording_status" @change="updateFilter('recording_status', $event.target.value)">
        <option v-for="option in recordingOptions" :key="option.value" :value="option.value">
          {{ option.label }}
        </option>
      </select>
    </label>

    <label class="field">
      <span>Copyright</span>
      <select :value="filters.copyright_status" @change="updateFilter('copyright_status', $event.target.value)">
        <option v-for="option in copyrightOptions" :key="option.value" :value="option.value">
          {{ option.label }}
        </option>
      </select>
    </label>

    <label class="field">
      <span>Sort</span>
      <select :value="filters.sort" @change="updateFilter('sort', $event.target.value)">
        <option v-for="option in sortOptions" :key="option.value" :value="option.value">
          {{ option.label }}
        </option>
      </select>
    </label>

    <div class="field-group">
      <label class="checkbox">
        <input
          type="checkbox"
          :checked="filters.service_music === 'true'"
          @change="updateFilter('service_music', $event.target.checked ? 'true' : '')"
        />
        <span>Service music only</span>
      </label>
      <label class="checkbox">
        <input
          type="checkbox"
          :checked="filters.has_score === 'true'"
          @change="updateFilter('has_score', $event.target.checked ? 'true' : '')"
        />
        <span>Has score</span>
      </label>
      <label class="checkbox">
        <input
          type="checkbox"
          :checked="filters.has_organ === 'true'"
          @change="updateFilter('has_organ', $event.target.checked ? 'true' : '')"
        />
        <span>Has organ reference</span>
      </label>
      <label class="checkbox">
        <input
          type="checkbox"
          :checked="filters.has_lyrics === 'true'"
          @change="updateFilter('has_lyrics', $event.target.checked ? 'true' : '')"
        />
        <span>Has lyrics</span>
      </label>
    </div>

    <button class="button button--ghost filter-card__clear" type="button" @click="$emit('clear')">
      Clear all filters
    </button>
  </div>
</template>
