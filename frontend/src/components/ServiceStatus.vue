<template>
  <div class="flex flex-wrap items-center gap-2">
    <div
      v-for="(service, key) in services"
      :key="key"
      class="rounded-full border px-3 py-2 shadow-sm backdrop-blur"
      :class="getStatusClass(service.status)"
    >
      <div class="flex items-center gap-2">
        <div class="flex h-6 w-6 items-center justify-center rounded-full bg-white/55">
          <div class="h-2.5 w-2.5 rounded-full" :class="getStatusDotClass(service.status)" />
        </div>
        <div>
          <div class="text-[10px] font-semibold uppercase tracking-[0.26em] text-slate-400">{{ key }}</div>
          <div class="text-xs font-medium text-slate-700">
            {{ getStatusLabel(service.status) }}
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted, onUnmounted, ref } from 'vue'
import { getServiceStatus } from '@/apis/commonApi'
import { useToast } from '@/components/ui/toast/use-toast'

interface ServiceStatus {
  status: 'running' | 'error' | 'unknown'
  message: string
}

interface Services {
  backend: ServiceStatus
  redis: ServiceStatus
}

const { toast } = useToast()
const services = ref<Services>({
  backend: { status: 'unknown', message: 'Checking...' },
  redis: { status: 'unknown', message: 'Checking...' },
})

let statusInterval: number | null = null

const getStatusClass = (status: string) => {
  switch (status) {
    case 'running':
      return 'border-emerald-200/70 bg-emerald-50/70'
    case 'error':
      return 'border-rose-200/70 bg-rose-50/70'
    default:
      return 'border-white/70 bg-white/72'
  }
}

const getStatusDotClass = (status: string) => {
  switch (status) {
    case 'running':
      return 'bg-emerald-500'
    case 'error':
      return 'bg-rose-500'
    default:
      return 'bg-slate-400'
  }
}

const getStatusLabel = (status: string) => {
  switch (status) {
    case 'running':
      return '运行正常'
    case 'error':
      return '连接异常'
    default:
      return '状态未知'
  }
}

const checkStatus = async () => {
  try {
    const response = await getServiceStatus()
    const oldStatus = { ...services.value }
    services.value = response.data as Services

    Object.keys(response.data).forEach((key) => {
      const serviceKey = key as keyof Services
      const newStatus = response.data[serviceKey].status
      const oldStatusValue = oldStatus[serviceKey].status

      if (newStatus === 'error' && oldStatusValue !== 'error') {
        toast({
          title: '服务警告',
          description: `${serviceKey.toUpperCase()} 服务连接失败: ${response.data[serviceKey].message}`,
          variant: 'destructive',
        })
      }
    })
  } catch (error) {
    console.error('Failed to check service status:', error)
    toast({
      title: '状态检查失败',
      description: '无法获取服务状态，请检查网络连接。',
      variant: 'destructive',
    })
  }
}

onMounted(() => {
  checkStatus()
  statusInterval = setInterval(checkStatus, 30000)
})

onUnmounted(() => {
  if (statusInterval) {
    clearInterval(statusInterval)
  }
})
</script>
