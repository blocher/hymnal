<script setup>
import { onMounted, ref } from 'vue'
import { RouterLink } from 'vue-router'
import ProgressMeter from '../components/ProgressMeter.vue'
import api from '../services/api'

const loading = ref(true)
const site = ref(null)

onMounted(async () => {
  try {
    const response = await api.get('/core/site')
    site.value = response.data
  } catch (error) {
    console.error('Failed to load site payload', error)
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <div class="page-stack" v-if="!loading && site">
    <section class="hero-panel">
      <div class="hero-panel__copy">
        <p class="eyebrow">Public archive, still growing</p>
        <h1>{{ site.settings.hero_title }}</h1>
        <p class="lede">
          {{ site.settings.hero_body }}
        </p>
        <div class="hero-panel__actions">
          <RouterLink to="/library" class="button button--primary">Explore the Library</RouterLink>
          <RouterLink to="/register" class="button button--ghost">Become a Submitter</RouterLink>
        </div>
      </div>
      <div class="hero-panel__card">
        <h2>Coverage so far</h2>
        <ProgressMeter
          label="Approved recordings"
          :count="site.global_progress.approved"
          :total="site.global_progress.total"
          tone="oxblood"
        />
        <ProgressMeter
          label="Pending review"
          :count="site.global_progress.pending_no_approved"
          :total="site.global_progress.total"
          tone="gold"
        />
        <ProgressMeter
          label="Still needed"
          :count="site.global_progress.needed"
          :total="site.global_progress.total"
          tone="evergreen"
        />
      </div>
    </section>

    <section class="section-panel">
      <div class="section-heading">
        <div>
          <p class="eyebrow">Hymnal progress</p>
          <h2>Where the archive stands</h2>
        </div>
        <RouterLink to="/library" class="section-link">Open the explorer</RouterLink>
      </div>
      <div class="metrics-grid">
        <article v-for="item in site.hymnal_progress" :key="item.hymnal.uuid" class="metric-card">
          <h3>{{ item.hymnal.name }}</h3>
          <p class="metric-card__count">{{ item.progress.total }} hymns</p>
          <ProgressMeter label="Approved" :count="item.progress.approved" :total="item.progress.total" tone="oxblood" />
          <ProgressMeter label="Pending" :count="item.progress.pending_no_approved" :total="item.progress.total" tone="gold" />
          <ProgressMeter label="Needed" :count="item.progress.needed" :total="item.progress.total" tone="evergreen" />
        </article>
      </div>
    </section>

    <section class="section-panel section-panel--split">
      <div>
        <div class="section-heading">
          <div>
            <p class="eyebrow">Priority hymns</p>
            <h2>Most needed next</h2>
          </div>
        </div>
        <div class="stack-list">
          <RouterLink
            v-for="hymn in site.priority_hymns"
            :key="hymn.uuid"
            :to="`/hymns/${hymn.uuid}`"
            class="stack-item"
          >
            <div>
              <p class="stack-item__meta">{{ hymn.hymnal.name }} · {{ hymn.display_number }}</p>
              <h3>{{ hymn.name }}</h3>
            </div>
            <span class="status-pill status-pill--needed">Needed</span>
          </RouterLink>
        </div>
      </div>

      <div>
        <div class="section-heading">
          <div>
            <p class="eyebrow">Recent additions</p>
            <h2>Newest catalog entries</h2>
          </div>
        </div>
        <div class="stack-list">
          <RouterLink
            v-for="hymn in site.recent_hymns"
            :key="hymn.uuid"
            :to="`/hymns/${hymn.uuid}`"
            class="stack-item"
          >
            <div>
              <p class="stack-item__meta">{{ hymn.hymnal.name }} · {{ hymn.display_number }}</p>
              <h3>{{ hymn.name }}</h3>
            </div>
            <span class="status-pill" :class="`status-pill--${hymn.recording_status}`">
              {{ hymn.recording_status }}
            </span>
          </RouterLink>
        </div>
      </div>
    </section>

    <section class="section-panel section-panel--split">
      <div class="callout-card">
        <p class="eyebrow">How to contribute</p>
        <h2>Join the recording effort</h2>
        <ol class="ordered-list">
          <li>Create an account and explore hymns that still need recordings.</li>
          <li>Claim a hymn, review its copyright status, and prepare your session.</li>
          <li>Upload the recording with public-domain consent and track review in your dashboard.</li>
        </ol>
        <RouterLink to="/register" class="button button--primary">Start contributing</RouterLink>
      </div>
      <div class="callout-card callout-card--map">
        <p class="eyebrow">Choir presence</p>
        <h2>See the choir map</h2>
        <p class="lede">
          Browse participating choirs, discover local contributors, and watch the geographic reach of the archive take shape.
        </p>
        <RouterLink to="/choirs/map" class="button button--ghost">Open choir map</RouterLink>
      </div>
    </section>
  </div>

  <div v-else class="empty-state-card">
    <h1>Loading the archive…</h1>
    <p>Site data is on its way.</p>
  </div>
</template>
