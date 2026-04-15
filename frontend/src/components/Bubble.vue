<script setup lang="ts">
import { cn } from '@/lib/utils'
import type { HTMLAttributes } from 'vue'
import { marked } from 'marked'
import { computed } from 'vue'
import { AgentType } from '@/utils/enum'

interface BubbleProps {
  type: 'agent' | 'user'
  agentType?: AgentType
  class?: HTMLAttributes['class']
  content: string
}

const props = withDefaults(defineProps<BubbleProps>(), {
  type: 'user',
})

const renderedContent = computed(() => marked.parse(props.content))

const bubbleMeta = computed(() => {
  if (props.type === 'user') {
    return {
      wrapper: 'justify-end',
      label: '你',
      tag: 'ME',
      tagClass: 'bg-sky-300 text-slate-950',
      labelClass: 'text-slate-300',
      bubbleClass: 'border-sky-300/20 bg-[linear-gradient(135deg,rgba(59,130,246,0.92),rgba(14,165,233,0.94))] text-white shadow-[0_20px_60px_rgba(59,130,246,0.16)]',
      proseClass: 'prose-invert',
    }
  }

  switch (props.agentType) {
    case AgentType.CODER:
      return {
        wrapper: 'justify-start',
        label: 'CoderAgent',
        tag: 'CO',
        tagClass: 'bg-emerald-400/12 text-emerald-200',
        labelClass: 'text-slate-400',
        bubbleClass: 'border-emerald-400/18 bg-emerald-400/10 text-emerald-50',
        proseClass: 'prose-invert',
      }
    case AgentType.WRITER:
      return {
        wrapper: 'justify-start',
        label: 'WriterAgent',
        tag: 'WR',
        tagClass: 'bg-indigo-300/12 text-indigo-100',
        labelClass: 'text-slate-400',
        bubbleClass: 'border-indigo-300/16 bg-indigo-300/10 text-indigo-50',
        proseClass: 'prose-invert',
      }
    case AgentType.MODELER:
      return {
        wrapper: 'justify-start',
        label: 'ModelerAgent',
        tag: 'MD',
        tagClass: 'bg-sky-300/12 text-sky-100',
        labelClass: 'text-slate-400',
        bubbleClass: 'border-sky-300/16 bg-sky-300/10 text-sky-50',
        proseClass: 'prose-invert',
      }
    default:
      return {
        wrapper: 'justify-start',
        label: 'Agent',
        tag: 'AI',
        tagClass: 'bg-white/10 text-slate-100',
        labelClass: 'text-slate-400',
        bubbleClass: 'border-white/10 bg-white/[0.06] text-slate-50',
        proseClass: 'prose-invert',
      }
  }
})
</script>

<template>
  <div :class="cn('flex w-full', bubbleMeta.wrapper, props.class)">
    <div class="flex max-w-[88%] flex-col gap-2">
      <div class="flex items-center gap-2" :class="props.type === 'user' ? 'justify-end' : 'justify-start'">
        <span class="rounded-full px-2.5 py-1 text-[10px] font-semibold uppercase tracking-[0.28em]" :class="bubbleMeta.tagClass">
          {{ bubbleMeta.tag }}
        </span>
        <span class="text-xs font-medium" :class="bubbleMeta.labelClass">{{ bubbleMeta.label }}</span>
      </div>

      <div
        :class="
          cn(
            'rounded-[1.5rem] border px-4 py-3 text-sm leading-7',
            bubbleMeta.bubbleClass,
            bubbleMeta.proseClass,
            'prose prose-sm max-w-none',
          )
        "
      >
        <div v-html="renderedContent" />
      </div>
    </div>
  </div>
</template>

<style>
.prose {
  @apply text-inherit;
}

.prose p {
  @apply my-1.5;
}

.prose p:not(:first-child) {
  @apply mt-2;
}

.prose h1,
.prose h2,
.prose h3,
.prose h4 {
  @apply my-2 font-semibold;
}

.prose h1 {
  @apply text-lg;
}

.prose h2 {
  @apply text-base;
}

.prose h3,
.prose h4 {
  @apply text-sm;
}

.prose ul,
.prose ol {
  @apply my-2 pl-5;
}

.prose ul {
  @apply list-disc;
}

.prose ol {
  @apply list-decimal;
}

.prose li {
  @apply my-1;
}

.prose code {
  @apply rounded bg-black/10 px-1.5 py-0.5;
}

.prose pre {
  @apply my-2 overflow-x-auto rounded-2xl bg-black/10 p-3;
  max-width: 100%;
  width: 100%;
}

.prose pre code {
  @apply bg-transparent p-0;
  @apply overflow-y-auto;
  max-width: 100%;
  white-space: pre-wrap;
  word-break: break-word;
}

.prose blockquote {
  @apply my-2 border-l-2 border-current pl-3 opacity-80 italic;
}

.prose a {
  @apply underline underline-offset-2 opacity-80 hover:opacity-100;
}

.prose img {
  @apply my-2 rounded-xl;
}

.prose table {
  @apply my-2 w-full;
}

.prose thead {
  @apply border-b border-current opacity-20;
}

.prose th {
  @apply p-2 text-left font-semibold;
}

.prose td {
  @apply border-t border-current p-2 opacity-10;
}

.prose-invert {
  @apply text-white;
}

.prose-invert code {
  @apply bg-white/10;
}

.prose-invert pre {
  @apply bg-white/10;
}

.prose thead *,
.prose td * {
  @apply opacity-100;
}
</style>
