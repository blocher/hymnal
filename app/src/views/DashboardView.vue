<script setup>
import { authState } from '../services/auth'
</script>

<template>
  <div class="space-y-8 animate-in fade-in duration-500">
    <header>
      <h1 class="text-3xl font-extrabold text-stone-900">Welcome, {{ authState.user?.email.split('@')[0] }}</h1>
      <p class="text-stone-600 mt-2">Manage your contributions and choir affiliations.</p>
    </header>

    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      <section class="bg-white rounded-2xl p-6 shadow-sm border border-stone-100 hover:shadow-md transition-shadow">
        <h2 class="text-xl font-bold text-stone-900 mb-4 flex items-center gap-2">
          <svg class="w-5 h-5 text-orange-500" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" /></svg>
          My Claims
        </h2>
        <div class="bg-stone-50 rounded-xl p-8 flex flex-col items-center justify-center text-center border-2 border-dashed border-stone-200">
          <p class="text-stone-500 font-medium">You have no active claims.</p>
          <button class="mt-4 text-orange-600 font-semibold hover:text-orange-700 transition-colors text-sm">Browse Hymns →</button>
        </div>
      </section>

      <section class="bg-white rounded-2xl p-6 shadow-sm border border-stone-100 hover:shadow-md transition-shadow">
        <h2 class="text-xl font-bold text-stone-900 mb-4 flex items-center gap-2">
          <svg class="w-5 h-5 text-orange-500" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 11a7 7 0 01-7 7m0 0a7 7 0 01-7-7m7 7v4m0 0H8m4 0h4m-4-8a3 3 0 01-3-3V5a3 3 0 116 0v6a3 3 0 01-3 3z" /></svg>
          My Submissions
        </h2>
        <div class="bg-stone-50 rounded-xl p-8 flex flex-col items-center justify-center text-center border-2 border-dashed border-stone-200">
          <p class="text-stone-500 font-medium">You have not uploaded any recordings.</p>
        </div>
      </section>

      <section class="bg-white rounded-2xl p-6 shadow-sm border border-stone-100 hover:shadow-md transition-shadow">
        <h2 class="text-xl font-bold text-stone-900 mb-4 flex items-center gap-2">
          <svg class="w-5 h-5 text-orange-500" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z" /></svg>
          My Choirs
        </h2>
        <div class="bg-stone-50 rounded-xl p-8 flex flex-col items-center justify-center text-center border-2 border-dashed border-stone-200">
          <button class="bg-stone-900 hover:bg-stone-800 text-white font-medium py-2 px-4 rounded-lg transition-colors shadow-sm text-sm">
            Register a Choir
          </button>
        </div>
      </section>
    </div>
  </div>
</template>
