<script setup lang="ts">
import { cn } from '@/lib/utils'
import type { HTMLAttributes } from 'vue'

interface SystemMessageProps {
  class?: HTMLAttributes['class']
  content: string
  type?: 'info' | 'warning' | 'success' | 'error'
}

const props = withDefaults(defineProps<SystemMessageProps>(), {
  type: 'info',
})

const typeStyles = {
  info: 'text-sky-100 bg-sky-400/12 border-sky-400/20',
  warning: 'text-indigo-100 bg-indigo-400/12 border-indigo-400/20',
  success: 'text-emerald-100 bg-emerald-400/12 border-emerald-400/20',
  error: 'text-rose-100 bg-rose-400/12 border-rose-400/20',
}
</script>

<template>
  <div class="flex justify-center py-1">
    <div :class="cn(
      'inline-flex items-center gap-1.5 rounded-full border px-3 py-1.5 text-xs font-medium shadow-sm backdrop-blur',
      typeStyles[props.type],
      props.class
    )">
      <!-- 不同类型的图标 -->
      <svg v-if="props.type === 'info'" class="w-3 h-3" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"
        fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <circle cx="12" cy="12" r="10" />
        <path d="M12 16v-4" />
        <path d="M12 8h.01" />
      </svg>
      <svg v-else-if="props.type === 'warning'" class="w-3 h-3" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"
        fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z" />
        <path d="M12 9v4" />
        <path d="M12 17h.01" />
      </svg>
      <svg v-else-if="props.type === 'success'" class="w-3 h-3" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"
        fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14" />
        <path d="M22 4L12 14.01l-3-3" />
      </svg>
      <svg v-else-if="props.type === 'error'" class="w-3 h-3" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"
        fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <circle cx="12" cy="12" r="10" />
        <path d="M15 9l-6 6" />
        <path d="M9 9l6 6" />
      </svg>

      <span class="leading-none">{{ props.content }}</span>
    </div>
  </div>
</template>
