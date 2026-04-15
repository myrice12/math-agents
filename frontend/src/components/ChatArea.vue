<script setup lang="ts">
import Bubble from './Bubble.vue'
import SystemMessage from './SystemMessage.vue'
import { computed, ref } from 'vue'
import Button from '@/components/ui/button/Button.vue'
import { Input } from '@/components/ui/input'
import { MessageCircle, Send, Sparkles } from 'lucide-vue-next'
import type { Message } from '@/utils/response'

const props = defineProps<{ messages: Message[] }>()

const inputValue = ref('')
const inputRef = ref<HTMLInputElement | null>(null)
const scrollRef = ref<HTMLDivElement | null>(null)

const messageCount = computed(() => props.messages.length)
const conversationHints = ['系统消息', 'Agent 推进', '用户补充']

const sendMessage = () => {
  if (!inputValue.value.trim()) return
  inputValue.value = ''
  inputRef.value?.focus()
}
</script>

<template>
  <div class="flex h-full flex-col p-3">
    <div class="flex h-full flex-col overflow-hidden rounded-[1.75rem] border border-white/10 bg-[linear-gradient(180deg,rgba(7,14,24,0.94),rgba(6,12,22,0.9))] text-white shadow-[0_24px_70px_rgba(2,8,23,0.32)] backdrop-blur">
      <div class="flex items-center justify-between border-b border-white/10 px-4 py-4">
        <div>
          <p class="text-xs font-semibold uppercase tracking-[0.28em] text-white/38">Conversation</p>
          <h2 class="mt-1 font-display text-lg font-bold text-white">任务消息流</h2>
        </div>
        <div class="status-pill-dark">
          <span class="h-1.5 w-1.5 rounded-full bg-emerald-400" />
          {{ messageCount }} 条消息
        </div>
      </div>

      <div ref="scrollRef" class="panel-grid flex-1 overflow-y-auto px-4 py-4">
        <div v-if="props.messages.length === 0" class="flex h-full min-h-[18rem] items-center justify-center">
          <div class="max-w-sm text-center">
            <div class="mx-auto flex h-16 w-16 items-center justify-center rounded-[1.5rem] brand-gradient text-white shadow-[0_20px_60px_rgba(59,130,246,0.18)]">
              <Sparkles class="h-6 w-6" />
            </div>
            <h3 class="mt-5 font-display text-2xl font-bold text-white">任务刚刚启动</h3>
            <p class="mt-2 text-sm leading-7 text-white/62">
              系统消息和用户输入会在这里持续累积。等 Agent 开始工作后，这里会变成完整的对话与过程记录。
            </p>
            <div class="mt-5 flex flex-wrap justify-center gap-2">
              <span v-for="hint in conversationHints" :key="hint" class="tech-chip px-3 py-1.5 text-xs">
                {{ hint }}
              </span>
            </div>
          </div>
        </div>

        <div v-else class="space-y-5">
          <template v-for="message in props.messages" :key="message.id">
            <Bubble v-if="message.msg_type === 'user'" type="user" :content="message.content || ''" />
            <Bubble
              v-else-if="message.msg_type === 'agent'"
              type="agent"
              :agent-type="message.agent_type"
              :content="message.content || ''"
            />
            <SystemMessage
              v-else-if="message.msg_type === 'system'"
              :content="message.content || ''"
              :type="message.type"
            />
          </template>
        </div>
      </div>

      <form class="border-t border-white/10 px-4 py-4" @submit.prevent="sendMessage">
        <div class="flex items-center gap-3 rounded-[1.25rem] border border-white/10 bg-white/[0.04] p-2 shadow-sm backdrop-blur">
          <div class="flex h-10 w-10 items-center justify-center rounded-[1rem] bg-white/[0.06] text-white/60 shadow-sm">
            <MessageCircle class="h-4 w-4" />
          </div>
          <Input
            ref="inputRef"
            v-model="inputValue"
            type="text"
            placeholder="当前输入框仅做本地占位，后续可接入实时追问。"
            class="flex-1 border-0 bg-transparent px-0 text-sm text-white shadow-none placeholder:text-white/32 focus-visible:ring-0"
            autocomplete="off"
          />
          <Button type="submit" class="h-11 rounded-[1rem] px-4" :disabled="!inputValue.trim()">
            <Send />
          </Button>
        </div>
      </form>
    </div>
  </div>
</template>

<style scoped>
.overflow-y-auto::-webkit-scrollbar {
  width: 4px;
}

.overflow-y-auto::-webkit-scrollbar-track {
  @apply bg-transparent;
}

.overflow-y-auto::-webkit-scrollbar-thumb {
  @apply rounded-full bg-white/15;
}

.overflow-y-auto::-webkit-scrollbar-thumb:hover {
  @apply bg-white/25;
}
</style>
