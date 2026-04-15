<script setup lang="ts">
import LoginForm from '@/components/LoginForm.vue'
import iconAsset from '@/assets/icon.png'
</script>

<template>
  <main class="page-shell flex min-h-svh items-center justify-center px-4 py-8 sm:px-6 lg:px-8">
    <div class="relative z-10 w-full max-w-6xl">
      <div class="mb-6 flex items-center justify-center">
        <router-link to="/" class="flex items-center gap-3 rounded-full border border-white/70 bg-white/80 px-4 py-2 shadow-sm backdrop-blur">
          <img :src="iconAsset" alt="math-agents" class="h-9 w-9 rounded-xl object-cover" />
          <div class="text-left">
            <p class="text-[11px] font-semibold uppercase tracking-[0.3em] text-slate-400">Unified Workspace</p>
            <div class="font-display text-lg font-bold text-slate-950">math-agents</div>
          </div>
        </router-link>
      </div>

      <LoginForm />
    </div>
  </main>
</template>
