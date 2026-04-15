<script setup lang="ts">
import {
  ResizableHandle,
  ResizablePanel,
  ResizablePanelGroup,
} from '@/components/ui/resizable'
import {
  Tabs,
  TabsContent,
  TabsList,
  TabsTrigger,
} from '@/components/ui/tabs'
import CoderEditor from '@/components/AgentEditor/CoderEditor.vue'
import WriterEditor from '@/components/AgentEditor/WriterEditor.vue'
import ModelerEditor from '@/components/AgentEditor/ModelerEditor.vue'
import ChatArea from '@/components/ChatArea.vue'
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { useTaskStore } from '@/stores/task'
import { getWriterSeque } from '@/apis/commonApi'
import Button from '@/components/ui/button/Button.vue'
import FilesSheet from '@/pages/task/components/FileSheet.vue'
import { Download } from 'lucide-vue-next'

const props = defineProps<{ task_id: string }>()
const taskStore = useTaskStore()

const writerSequence = ref<string[]>([])

const agentTabs = [
  {
    value: 'modeler',
    label: 'ModelerAgent',
    subtitle: '建模策略与问题拆解',
  },
  {
    value: 'coder',
    label: 'CoderAgent',
    subtitle: '代码实验与结果迭代',
  },
  {
    value: 'writer',
    label: 'WriterAgent',
    subtitle: '论文草稿与结构整理',
  },
]

const startTime = ref<number>(Date.now())
const currentTime = ref<number>(Date.now())
let timer: ReturnType<typeof setInterval> | null = null

const formatDuration = (ms: number): string => {
  const seconds = Math.floor(ms / 1000)
  const hours = Math.floor(seconds / 3600)
  const minutes = Math.floor((seconds % 3600) / 60)
  const remainingSeconds = seconds % 60

  if (hours > 0) {
    return `${hours}h ${minutes}m ${remainingSeconds}s`
  }
  if (minutes > 0) {
    return `${minutes}m ${remainingSeconds}s`
  }

  return `${remainingSeconds}s`
}

const runningDuration = ref<string>('0s')
const updateDuration = () => {
  currentTime.value = Date.now()
  runningDuration.value = formatDuration(currentTime.value - startTime.value)
}

const writerStatus = computed(() => {
  if (writerSequence.value.length === 0) {
    return 'Writer 正在准备工作区'
  }

  return `Writer 序列 ${writerSequence.value.length} 步`
})

const messageCount = computed(() => taskStore.chatMessages.length)
const workspaceSignals = computed(() => [
  { label: 'Task', value: props.task_id },
  { label: 'Elapsed', value: runningDuration.value },
  { label: 'Messages', value: `${messageCount.value} 条` },
  { label: 'Writer', value: writerStatus.value },
])

onMounted(async () => {
  taskStore.connectWebSocket(props.task_id)
  const res = await getWriterSeque()
  writerSequence.value = Array.isArray(res.data) ? res.data : []

  timer = setInterval(updateDuration, 1000)
  updateDuration()
})

onBeforeUnmount(() => {
  taskStore.closeWebSocket()
  if (timer) {
    clearInterval(timer)
    timer = null
  }
})
</script>

<template>
  <div class="page-shell">
    <div class="relative z-10 mx-auto h-svh max-w-[104rem] p-3 md:p-4">
      <div class="glass-panel-strong h-full overflow-hidden p-[1px]">
        <div class="workspace-shell flex h-full flex-col gap-3 rounded-[1.9rem] p-2 md:p-3">
          <div class="tech-surface-soft px-4 py-4 md:px-5">
            <div class="flex flex-col gap-4 xl:flex-row xl:items-start xl:justify-between">
              <div class="space-y-3">
                <div class="flex flex-wrap items-center gap-2">
                  <span class="section-label border-white/10 bg-white/[0.05] text-white/70">Task Workspace</span>
                  <span class="tech-chip px-3 py-1 font-mono text-xs">{{ props.task_id }}</span>
                </div>
                <div>
                  <h1 class="font-display text-2xl font-bold text-white">研究任务正在运行中。</h1>
                  <p class="mt-1 text-sm leading-6 text-white/62">
                    这里汇集消息流、Agent 编辑器与工作区文件，让一次建模任务能够被持续观察、继续编辑和完整交付。
                  </p>
                </div>
                <div class="flex flex-wrap gap-2">
                  <span v-for="item in workspaceSignals" :key="item.label" class="status-pill-dark">
                    <span class="text-white/45">{{ item.label }}</span>
                    <span class="font-semibold text-white">{{ item.value }}</span>
                  </span>
                </div>
              </div>

              <div class="flex flex-wrap items-center gap-2">
                <Button
                  variant="outline"
                  class="h-10 rounded-full border-white/10 bg-white/5 px-4 text-white hover:bg-white/10 hover:text-white"
                  @click="taskStore.downloadMessages"
                >
                  <Download />
                  下载消息
                </Button>
                <FilesSheet />
              </div>
            </div>
          </div>

          <ResizablePanelGroup direction="horizontal" class="h-full min-h-0 rounded-[1.75rem] border border-white/10 bg-white/[0.03]">
            <ResizablePanel :default-size="38" class="h-full min-w-0">
              <ChatArea :messages="taskStore.chatMessages" />
            </ResizablePanel>

            <ResizableHandle class="bg-transparent before:h-16 before:w-1.5 before:rounded-full before:bg-white/12" />

            <ResizablePanel :default-size="62" class="h-full min-w-0">
              <div class="flex h-full min-w-0 flex-col">
                <Tabs default-value="modeler" class="flex h-full w-full flex-col">
                  <div class="flex flex-col gap-4 border-b border-white/10 px-4 py-4 md:px-5">
                    <div class="flex flex-wrap items-center justify-between gap-3">
                      <div class="space-y-1">
                        <p class="text-xs font-semibold uppercase tracking-[0.28em] text-white/40">Agents</p>
                        <p class="text-sm text-white/65">不同角色共享同一条任务上下文，但各自保留独立工作区。</p>
                      </div>
                    </div>

                    <TabsList class="h-auto flex-wrap justify-start gap-2 rounded-[1.4rem] bg-white/[0.04] p-1.5">
                      <TabsTrigger
                        v-for="tab in agentTabs"
                        :key="tab.value"
                        :value="tab.value"
                        class="rounded-[1rem] border border-transparent px-3 py-2 text-left text-white/68 transition data-[state=active]:border-white/10 data-[state=active]:bg-white/10 data-[state=active]:text-white"
                      >
                        <div class="flex flex-col items-start">
                          <span class="text-sm font-semibold">{{ tab.label }}</span>
                          <span class="text-[11px] opacity-70">{{ tab.subtitle }}</span>
                        </div>
                      </TabsTrigger>
                    </TabsList>
                  </div>

                  <TabsContent value="modeler" class="min-w-0 flex-1 overflow-hidden p-2 md:p-3">
                    <ModelerEditor />
                  </TabsContent>

                  <TabsContent value="coder" class="min-w-0 flex-1 overflow-hidden p-2 md:p-3">
                    <CoderEditor />
                  </TabsContent>

                  <TabsContent value="writer" class="min-w-0 flex-1 overflow-hidden p-2 md:p-3">
                    <WriterEditor :messages="taskStore.writerMessages" :writerSequence="writerSequence" />
                  </TabsContent>
                </Tabs>
              </div>
            </ResizablePanel>
          </ResizablePanelGroup>
        </div>
      </div>
    </div>
  </div>
</template>
