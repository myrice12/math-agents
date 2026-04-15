<script setup lang="ts">
import { computed, ref } from 'vue'
import Button from '@/components/ui/button/Button.vue'
import { FileUp, Rocket, ChevronLeft, ChevronRight, FileText, Languages, ScrollText, X } from 'lucide-vue-next'
import { Textarea } from '@/components/ui/textarea'
import {
  Select,
  SelectContent,
  SelectGroup,
  SelectItem,
  SelectLabel,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'
import FileConfirmDialog from './FileConfirmDialog.vue'
import { submitModelingTask } from '@/apis/submitModelingApi'
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { useRouter } from 'vue-router'
import { useTaskStore } from '@/stores/task'
import { useToast } from '@/components/ui/toast'
import { useApiKeyStore } from '@/stores/apiKeys'
import { saveApiConfig } from '@/apis/apiKeyApi'

const taskStore = useTaskStore()
const { toast } = useToast()
const apiKeyStore = useApiKeyStore()
const currentStep = ref(1)
const fileConfirmDialog = ref<InstanceType<typeof FileConfirmDialog> | null>(null)

const uploadedFiles = ref<File[]>([])
const question = ref('')
const selectedOptions = ref({
  template: '国赛',
  language: '中文',
  format: 'Markdown',
})
type SelectOptionKey = 'template' | 'language' | 'format'

const stepMeta = [
  {
    index: 1,
    title: '上传材料',
  },
  {
    index: 2,
    title: '配置任务',
  },
]

const selectConfig: Array<{
  key: SelectOptionKey
  label: string
  placeholder: string
  icon: typeof FileText
  options: string[]
}> = [
  {
    key: 'template',
    label: '模板',
    placeholder: '选择模板',
    icon: FileText,
    options: ['国赛', '美赛'],
  },
  {
    key: 'language',
    label: '语言',
    placeholder: '选择语言',
    icon: Languages,
    options: ['中文', '英文'],
  },
  {
    key: 'format',
    label: '格式',
    placeholder: '选择格式',
    icon: ScrollText,
    options: ['Markdown', 'LaTeX'],
  },
]

const showUploadSuccess = ref(false)
const showSubmitSuccess = ref(false)
const taskId = ref<string | null>(null)
const fileInput = ref<HTMLInputElement | null>(null)
const recentUploadCount = ref(0)

const progressWidth = computed(() => `${(currentStep.value / stepMeta.length) * 100}%`)
const questionLength = computed(() => question.value.trim().length)
const taskSummaryRows = computed(() => [
  { label: '模板', value: selectedOptions.value.template },
  { label: '语言', value: selectedOptions.value.language },
  { label: '格式', value: selectedOptions.value.format },
  { label: '附件', value: `${uploadedFiles.value.length} 个` },
])
const launchSignals = computed(() => [
  {
    label: '附件',
    value: uploadedFiles.value.length > 0 ? `${uploadedFiles.value.length} 个文件` : '可选',
    active: uploadedFiles.value.length > 0,
  },
  {
    label: '题面',
    value: questionLength.value > 0 ? `${questionLength.value} 字` : '待粘贴',
    active: questionLength.value > 0,
  },
  {
    label: '模型',
    value: apiKeyStore.isEmpty ? '待配置' : '已就绪',
    active: !apiKeyStore.isEmpty,
  },
])

const nextStep = () => {
  if (currentStep.value < stepMeta.length) {
    currentStep.value++
  }
}

const prevStep = () => {
  if (currentStep.value > 1) {
    currentStep.value--
  }
}

const getFileKey = (file: File) => `${file.name}-${file.size}-${file.lastModified}`

const openFilePicker = () => {
  fileInput.value?.click()
}

const handleFileUpload = (event: Event) => {
  const input = event.target as HTMLInputElement
  if (input.files && input.files.length > 0) {
    const mergedFiles = new Map(uploadedFiles.value.map((file) => [getFileKey(file), file]))
    const nextFiles = Array.from(input.files)

    for (const file of nextFiles) {
      mergedFiles.set(getFileKey(file), file)
    }

    recentUploadCount.value = mergedFiles.size - uploadedFiles.value.length
    uploadedFiles.value = Array.from(mergedFiles.values())
    input.value = ''

    if (recentUploadCount.value > 0) {
      showUploadSuccess.value = true
      setTimeout(() => {
        showUploadSuccess.value = false
      }, 1200)
    }
  }
}

const removeFile = (fileToRemove: File) => {
  const targetKey = getFileKey(fileToRemove)
  uploadedFiles.value = uploadedFiles.value.filter((file) => getFileKey(file) !== targetKey)
}

const clearFiles = () => {
  uploadedFiles.value = []
}

const router = useRouter()

const handleSubmit = async () => {
  try {
    if (apiKeyStore.isEmpty) {
      toast({
        title: '请先配置 API Key',
        description: '在侧边栏头像菜单中打开 API Key 配置，再重新提交任务。',
        variant: 'destructive',
      })
      return
    }

    await saveApiConfig({
      coordinator: apiKeyStore.coordinatorConfig,
      modeler: apiKeyStore.modelerConfig,
      coder: apiKeyStore.coderConfig,
      writer: apiKeyStore.writerConfig,
      openalex_email: apiKeyStore.openalexEmail,
    })

    if (uploadedFiles.value.length === 0) {
      if (!fileConfirmDialog.value) return

      const shouldContinue = await fileConfirmDialog.value.openConfirmDialog()
      if (!shouldContinue) {
        toast({
          title: '请先上传文件',
          description: '如果没有附件，也可以在确认后继续创建任务。',
          variant: 'destructive',
        })
        return
      }
    }

    const response = await submitModelingTask(
      {
        ques_all: question.value,
        comp_template: selectedOptions.value.template,
        format_output: selectedOptions.value.format,
      },
      uploadedFiles.value,
    )

    taskId.value = response?.data?.task_id ?? null
    taskStore.addUserMessage(question.value)

    showSubmitSuccess.value = true
    setTimeout(() => {
      showSubmitSuccess.value = false
    }, 2500)

    router.push(`/task/${taskId.value}`)
    toast({
      title: '任务提交成功',
      description: `任务已启动，编号为：${taskId.value}`,
    })
  } catch (error) {
    console.error('任务提交失败:', error)
    toast({
      title: '任务提交失败',
      description: '请检查 API Key、网络连接或后端服务状态。',
      variant: 'destructive',
    })
  }
}
</script>

<template>
  <div class="relative w-full">
    <Transition name="fade">
      <div v-if="showUploadSuccess" class="fixed right-4 top-4 z-50">
        <Alert class="border-emerald-200 bg-white/95 shadow-xl backdrop-blur">
          <Rocket class="h-4 w-4 text-emerald-500" />
          <AlertTitle>文件上传成功</AlertTitle>
          <AlertDescription>本次新增 {{ recentUploadCount }} 个文件，当前共 {{ uploadedFiles.length }} 个。</AlertDescription>
        </Alert>
      </div>
    </Transition>

    <Transition name="fade">
      <div v-if="showSubmitSuccess" class="fixed right-4 top-4 z-50">
        <Alert class="border-slate-200 bg-white/95 shadow-xl backdrop-blur">
          <Rocket class="h-4 w-4 text-primary" />
          <AlertTitle>任务提交成功</AlertTitle>
          <AlertDescription>任务编号：{{ taskId }}</AlertDescription>
        </Alert>
      </div>
    </Transition>

    <div class="glass-panel overflow-hidden">
      <div class="border-b border-slate-200/70 px-6 py-6">
        <div class="flex flex-col gap-5 lg:flex-row lg:items-end lg:justify-between">
          <div class="max-w-xl">
            <div class="flex flex-wrap items-center gap-3">
              <div class="section-label">
                <Rocket class="h-3.5 w-3.5" />
                Launch
              </div>
              <span class="status-pill">
                <span class="h-1.5 w-1.5 rounded-full bg-primary" />
                Step {{ currentStep }} / {{ stepMeta.length }}
              </span>
            </div>
            <h2 class="mt-4 font-display text-3xl font-bold text-slate-950">从这里启动任务。</h2>
            <p class="mt-2 text-sm leading-6 text-slate-600">
              附件可选，题面可整段粘贴，确认后直接进入工作台。
            </p>
          </div>

          <div class="flex flex-wrap gap-2">
            <button
              v-for="step in stepMeta"
              :key="step.index"
              type="button"
              class="rounded-full border px-4 py-2.5 text-sm font-medium transition-all"
              :class="
                currentStep === step.index
                  ? 'border-sky-500 bg-sky-600 text-white shadow-[0_16px_30px_rgba(37,99,235,0.18)]'
                  : 'border-white/70 bg-white/72 text-slate-600'
              "
              @click="currentStep = step.index"
            >
              Step {{ step.index }} · {{ step.title }}
            </button>
          </div>
        </div>

        <div class="mt-5 rounded-full bg-sky-100/80 p-1">
          <div class="h-2 rounded-full brand-gradient shadow-[0_0_30px_rgba(59,130,246,0.22)] transition-all duration-300" :style="{ width: progressWidth }" />
        </div>
      </div>

      <div v-if="currentStep === 1" class="grid gap-5 px-6 py-6 xl:grid-cols-[1.16fr_0.84fr]">
        <div
          class="signal-beam rounded-[2rem] border border-dashed border-sky-300/40 bg-[linear-gradient(180deg,rgba(244,249,255,0.94),rgba(255,255,255,0.8))] p-8 text-center transition-all duration-200 hover:-translate-y-0.5 hover:border-sky-400/60"
          @click="openFilePicker"
        >
          <input
            ref="fileInput"
            type="file"
            class="hidden"
            accept=".pdf,.txt,.csv,.xlsx"
            multiple
            @change="handleFileUpload"
          >

          <div class="mx-auto w-fit rounded-full border border-sky-100/80 bg-white/84 px-3 py-1 text-[11px] font-semibold uppercase tracking-[0.28em] text-sky-700">
            Attachments
          </div>
          <div class="mx-auto mt-6 flex h-16 w-16 items-center justify-center rounded-[1.5rem] brand-gradient text-white shadow-[0_18px_45px_rgba(59,130,246,0.2)]">
            <FileUp class="h-7 w-7" />
          </div>

          <h3 class="mt-6 font-display text-2xl font-bold text-slate-950">上传题目附件</h3>
          <p class="mt-3 text-sm leading-7 text-slate-600">
            支持 `.pdf`、`.txt`、`.csv`、`.xlsx`，可多次选择并累计上传。
          </p>

          <div class="mt-5 flex flex-wrap justify-center gap-2">
            <span class="status-pill">.pdf</span>
            <span class="status-pill">.txt</span>
            <span class="status-pill">.csv</span>
            <span class="status-pill">.xlsx</span>
          </div>
        </div>

        <div class="rounded-[1.75rem] border border-white/70 bg-white/78 p-5 shadow-sm">
          <p class="text-xs font-semibold uppercase tracking-[0.28em] text-slate-400">当前状态</p>
          <div class="mt-4 space-y-3">
            <div
              v-for="item in launchSignals"
              :key="item.label"
              class="flex items-center justify-between rounded-2xl border px-4 py-3"
              :class="item.active ? 'border-sky-200 bg-sky-50/80 text-sky-700' : 'border-slate-200 bg-slate-50/80 text-slate-500'"
            >
              <span class="font-medium">{{ item.label }}</span>
              <span class="text-sm font-semibold">{{ item.value }}</span>
            </div>
          </div>

          <div class="mt-5 border-t border-sky-100/80 pt-4">
            <div class="flex items-center justify-between gap-3">
              <p class="text-xs font-semibold uppercase tracking-[0.28em] text-slate-400">附件列表</p>
              <div class="flex items-center gap-2">
                <button
                  type="button"
                  class="rounded-full border border-sky-100 bg-sky-50 px-3 py-1.5 text-xs font-medium text-sky-700 transition hover:bg-sky-100"
                  @click.stop="openFilePicker"
                >
                  继续添加
                </button>
                <button
                  v-if="uploadedFiles.length > 0"
                  type="button"
                  class="rounded-full border border-slate-200 bg-white px-3 py-1.5 text-xs font-medium text-slate-500 transition hover:border-slate-300 hover:text-slate-700"
                  @click.stop="clearFiles"
                >
                  清空
                </button>
              </div>
            </div>
            <div v-if="uploadedFiles.length > 0" class="mt-4 space-y-2.5">
              <div
                v-for="file in uploadedFiles"
                :key="getFileKey(file)"
                class="flex items-center justify-between rounded-2xl border border-white bg-white px-4 py-3"
              >
                <div class="min-w-0">
                  <div class="truncate font-medium text-slate-900">{{ file.name }}</div>
                  <div class="mt-1 text-xs text-slate-500">{{ (file.size / 1024).toFixed(1) }} KB</div>
                </div>
                <button
                  type="button"
                  class="ml-3 flex h-8 w-8 shrink-0 items-center justify-center rounded-full border border-slate-200 text-slate-400 transition hover:border-slate-300 hover:text-slate-700"
                  @click.stop="removeFile(file)"
                >
                  <X class="h-4 w-4" />
                </button>
              </div>
            </div>
            <div v-else class="mt-4 rounded-2xl border border-dashed border-slate-200 px-4 py-5 text-sm leading-7 text-slate-500">
              还没有上传附件，可以直接继续下一步。
            </div>
          </div>
        </div>

        <div class="flex justify-end xl:col-span-2">
          <Button class="h-11 rounded-full px-5" @click="nextStep">
            继续配置
            <ChevronRight />
          </Button>
        </div>
      </div>

      <div v-else class="grid gap-5 px-6 py-6 xl:grid-cols-[1.12fr_0.88fr]">
        <div class="space-y-4">
          <div class="rounded-[1.75rem] border border-white/70 bg-white/74 p-5 shadow-sm">
            <label class="text-sm font-semibold text-slate-800">粘贴完整题目</label>
            <Textarea
              v-model="question"
              placeholder="把题目背景、条件、小问和补充说明整体粘贴到这里。"
              class="mt-3 min-h-[260px] rounded-[1.6rem] border-white bg-white/84 px-4 py-4 text-base text-slate-800 shadow-none placeholder:text-slate-400 focus-visible:ring-2"
            />
          </div>

          <div class="grid gap-3 md:grid-cols-3">
            <div
              v-for="item in selectConfig"
              :key="item.key"
              class="rounded-[1.5rem] border border-white/70 bg-white/72 p-4 shadow-sm"
            >
              <div class="flex items-center gap-2 text-sm font-semibold text-slate-800">
                <component :is="item.icon" class="h-4 w-4 text-slate-500" />
                {{ item.label }}
              </div>
              <Select v-model="selectedOptions[item.key]">
                <SelectTrigger class="mt-3 h-12 rounded-2xl border-white bg-white/92 shadow-sm">
                  <SelectValue :placeholder="item.placeholder" />
                </SelectTrigger>
                <SelectContent>
                  <SelectGroup>
                    <SelectLabel>{{ item.label }}</SelectLabel>
                    <SelectItem v-for="option in item.options" :key="option" :value="option">
                      {{ option }}
                    </SelectItem>
                  </SelectGroup>
                </SelectContent>
              </Select>
            </div>
          </div>
        </div>

        <div class="rounded-[1.75rem] border border-sky-100/80 bg-[linear-gradient(180deg,rgba(247,251,255,0.95),rgba(240,247,255,0.86))] p-5 shadow-sm">
          <p class="text-xs font-semibold uppercase tracking-[0.28em] text-slate-400">任务摘要</p>
          <div class="mt-4 space-y-2.5 text-sm">
            <div
              v-for="row in taskSummaryRows"
              :key="row.label"
              class="flex items-center justify-between rounded-2xl border border-white/80 bg-white/82 px-4 py-3"
            >
              <span class="text-slate-500">{{ row.label }}</span>
              <span class="font-semibold text-slate-900">{{ row.value }}</span>
            </div>
          </div>

          <div class="mt-4 rounded-[1.35rem] border border-sky-100/80 bg-sky-50/80 px-4 py-3 text-sm leading-6 text-sky-700">
            准备完成后，直接开始分析并进入工作台。
          </div>

          <div class="mt-4 flex flex-wrap gap-2">
            <span
              v-for="item in launchSignals"
              :key="item.label"
              class="rounded-full border px-3 py-2 text-sm"
              :class="item.active ? 'border-sky-200 bg-sky-50 text-sky-700' : 'border-slate-200 bg-white text-slate-500'"
            >
              {{ item.label }} · {{ item.value }}
            </span>
          </div>
        </div>

        <div class="flex items-center justify-between xl:col-span-2">
          <Button variant="outline" class="h-11 rounded-full border-slate-200 bg-white px-5" @click="prevStep">
            <ChevronLeft />
            返回上一步
          </Button>
          <Button class="h-11 rounded-full px-5" @click="handleSubmit">
            开始分析
            <Rocket />
          </Button>
        </div>
      </div>
    </div>

    <FileConfirmDialog ref="fileConfirmDialog" />
  </div>
</template>
