<script setup>
</script>

<template>
  <div class="space-y-6 animate-in fade-in duration-500">
    <div>
      <h1 class="text-3xl font-extrabold text-stone-900">Choir Map</h1>
      <p class="text-stone-600 mt-2">Discover participating choirs around the world.</p>
    </div>
    <div class="w-full h-[600px] bg-stone-200 rounded-2xl border border-stone-200 shadow-inner flex items-center justify-center relative overflow-hidden">
      <div class="absolute inset-0 bg-stone-300 opacity-20 bg-[radial-gradient(#d6d3d1_1px,transparent_1px)] [background-size:16px_16px]"></div>
      <p class="text-stone-500 font-medium z-10 flex items-center gap-2">
        <svg class="w-6 h-6 text-orange-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z" />
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 11a3 3 0 11-6 0 3 3 0 016 0z" />
        </svg>
        Interactive Mapbox integration goes here.
      </p>
    </div>
  </div>
</template>
