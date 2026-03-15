<script setup>
</script>

<template>
  <div class="space-y-6 animate-in fade-in duration-500">
    <header class="flex items-center justify-between border-b border-stone-200 pb-6">
      <div>
        <h1 class="text-3xl font-extrabold text-stone-900">Approval Queue</h1>
        <p class="text-stone-600 mt-1">Review pending recordings submitted by users.</p>
      </div>
      <span class="bg-orange-100 text-orange-800 text-sm font-bold px-3 py-1 rounded-full">
        0 Pending
      </span>
    </header>

    <div class="bg-white rounded-2xl p-12 shadow-sm border border-stone-100 text-center flex flex-col items-center justify-center min-h-[400px]">
      <div class="w-16 h-16 bg-stone-100 rounded-full flex items-center justify-center mb-4">
        <svg class="w-8 h-8 text-stone-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
        </svg>
      </div>
      <h3 class="text-xl font-bold text-stone-900 mb-2">All caught up!</h3>
      <p class="text-stone-500">There are no pending recordings in the queue.</p>
    </div>
  </div>
</template>
