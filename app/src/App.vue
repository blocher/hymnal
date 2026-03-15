<template>
  <div class="min-h-screen bg-stone-50 text-stone-900 font-sans antialiased">
    <nav class="bg-white border-b border-stone-200 px-6 py-4 flex items-center justify-between shadow-sm sticky top-0 z-50">
      <div class="flex items-center gap-6">
        <div class="text-xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-orange-600 to-amber-600">
          Hymnal Recording Library
        </div>
        <div class="hidden md:flex gap-4">
          <router-link to="/" class="text-stone-600 hover:text-orange-600 font-medium transition-colors" active-class="text-orange-600">Browse</router-link>
          <router-link to="/map" class="text-stone-600 hover:text-orange-600 font-medium transition-colors" active-class="text-orange-600">Choir Map</router-link>
        </div>
      </div>
      <div>
        <router-link to="/dashboard" class="text-sm font-medium px-4 py-2 rounded-full border border-stone-200 hover:border-orange-600 hover:text-orange-600 transition-all bg-white shadow-sm">
          Submitter Dashboard
        </router-link>
      </div>
    </nav>
    <main class="max-w-7xl mx-auto px-4 py-8 sm:px-6 lg:px-8">
      <router-view />
    </main>
  </div>
</template>
