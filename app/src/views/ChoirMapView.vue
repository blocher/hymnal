<script setup>
import mapboxgl from 'mapbox-gl'
import 'mapbox-gl/dist/mapbox-gl.css'
import { onMounted, onUnmounted, ref } from 'vue'
import api from '../services/api'

const loading = ref(true)
const choirs = ref([])
const mapContainer = ref(null)
const token = import.meta.env.VITE_MAPBOX_TOKEN || ''
let map

function createFeatureCollection(items) {
  return {
    type: 'FeatureCollection',
    features: items
      .filter((choir) => choir.latitude && choir.longitude)
      .map((choir) => ({
        type: 'Feature',
        properties: {
          name: choir.choir_name,
          city: choir.city || '',
          state: choir.state || '',
          description: choir.description || '',
        },
        geometry: {
          type: 'Point',
          coordinates: [choir.longitude, choir.latitude],
        },
      })),
  }
}

function initMap() {
  if (!token || !mapContainer.value) return
  const mappedChoirs = createFeatureCollection(choirs.value)
  if (!mappedChoirs.features.length) return

  mapboxgl.accessToken = token
  map = new mapboxgl.Map({
    container: mapContainer.value,
    style: 'mapbox://styles/mapbox/light-v11',
    center: [-98.5795, 39.8283],
    zoom: 3.2,
  })

  map.on('load', () => {
    map.addSource('choirs', {
      type: 'geojson',
      data: mappedChoirs,
      cluster: true,
      clusterMaxZoom: 12,
      clusterRadius: 40,
    })

    map.addLayer({
      id: 'choir-clusters',
      type: 'circle',
      source: 'choirs',
      filter: ['has', 'point_count'],
      paint: {
        'circle-color': '#5a2a2a',
        'circle-radius': ['step', ['get', 'point_count'], 18, 10, 24, 30, 32],
      },
    })

    map.addLayer({
      id: 'choir-cluster-count',
      type: 'symbol',
      source: 'choirs',
      filter: ['has', 'point_count'],
      layout: {
        'text-field': ['get', 'point_count_abbreviated'],
        'text-size': 12,
      },
      paint: { 'text-color': '#f3eee4' },
    })

    map.addLayer({
      id: 'choir-points',
      type: 'circle',
      source: 'choirs',
      filter: ['!', ['has', 'point_count']],
      paint: {
        'circle-color': '#1f4b43',
        'circle-radius': 8,
        'circle-stroke-width': 2,
        'circle-stroke-color': '#f3eee4',
      },
    })

    map.on('click', 'choir-clusters', async (event) => {
      const features = map.queryRenderedFeatures(event.point, { layers: ['choir-clusters'] })
      const clusterId = features[0].properties.cluster_id
      const source = map.getSource('choirs')
      source.getClusterExpansionZoom(clusterId, (error, zoom) => {
        if (error) return
        map.easeTo({ center: features[0].geometry.coordinates, zoom })
      })
    })

    map.on('click', 'choir-points', (event) => {
      const feature = event.features?.[0]
      if (!feature) return
      new mapboxgl.Popup({ offset: 16 })
        .setLngLat(feature.geometry.coordinates)
        .setHTML(`
          <div style="font-family: 'Source Sans 3', sans-serif;">
            <strong>${feature.properties.name}</strong><br />
            ${feature.properties.city}${feature.properties.city && feature.properties.state ? ', ' : ''}${feature.properties.state}
          </div>
        `)
        .addTo(map)
    })
  })
}

onMounted(async () => {
  try {
    const response = await api.get('/submissions/choirs')
    choirs.value = response.data
    initMap()
  } catch (error) {
    console.error('Failed to load choirs', error)
  } finally {
    loading.value = false
  }
})

onUnmounted(() => {
  map?.remove()
})
</script>

<template>
  <div class="page-stack">
    <section class="section-panel">
      <div class="section-heading">
        <div>
          <p class="eyebrow">Choir map</p>
          <h1>Where contributors are singing</h1>
        </div>
      </div>

      <div v-if="loading" class="empty-state-card">
        <h2>Loading choirs…</h2>
      </div>

      <div v-else-if="!token" class="empty-state-card">
        <h2>Mapbox token not configured</h2>
        <p>Add <code>VITE_MAPBOX_TOKEN</code> to render the interactive choir map.</p>
      </div>

      <div v-else-if="!choirs.some((choir) => choir.latitude && choir.longitude)" class="empty-state-card">
        <h2>No geocoded choirs yet</h2>
        <p>
          Choir locations will appear here once submitters create choir profiles with mappable addresses.
        </p>
      </div>

      <div v-else class="map-shell">
        <div ref="mapContainer" class="map-shell__canvas"></div>
        <aside class="map-shell__sidebar">
          <h2>Participating choirs</h2>
          <div class="stack-list">
            <article v-for="choir in choirs" :key="choir.uuid" class="stack-item">
              <div>
                <p class="stack-item__meta">{{ choir.city }}{{ choir.city && choir.state ? ', ' : '' }}{{ choir.state }}</p>
                <h3>{{ choir.choir_name }}</h3>
                <p class="stack-item__copy">{{ choir.description || 'Awaiting choir description.' }}</p>
              </div>
            </article>
          </div>
        </aside>
      </div>
    </section>
  </div>
</template>
