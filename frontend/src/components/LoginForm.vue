<script setup lang="ts">
import Button from '@/components/ui/button/Button.vue'
import { ArrowRight, Home, KeyRound, Rocket } from 'lucide-vue-next'

const accessPoints = [
  {
    icon: Rocket,
    title: '直接进入工作台',
    desc: '把题面和附件提交进去，马上开始任务。',
  },
  {
    icon: KeyRound,
    title: '在侧边栏配置 API Key',
    desc: '按角色配置模型后，就可以继续完整流程。',
  },
]
</script>

<template>
  <div class="overflow-hidden rounded-[2rem] border border-white/80 bg-white/90 shadow-[0_28px_80px_rgba(15,23,42,0.09)]">
    <div class="p-8 md:p-10">
      <div class="section-label">
        <Rocket class="h-3.5 w-3.5" />
        Workspace Setup
      </div>

      <h1 class="mt-5 font-display text-4xl font-bold tracking-tight text-slate-950">
        配置 math-agents。
      </h1>
      <p class="mt-4 max-w-2xl text-base leading-8 text-slate-600">
        当前版本不依赖独立账号体系。进入工作台后配置 API Key，即可启动建模任务。
      </p>

      <div class="mt-8 grid gap-4 md:grid-cols-2">
        <div
          v-for="item in accessPoints"
          :key="item.title"
          class="rounded-[1.5rem] border border-slate-200/70 bg-slate-50/80 p-4 transition duration-300 hover:-translate-y-1 hover:shadow-[0_18px_40px_rgba(15,23,42,0.08)]"
        >
          <div class="flex items-start gap-3">
            <div class="flex h-11 w-11 items-center justify-center rounded-2xl brand-gradient text-white">
              <component :is="item.icon" class="h-5 w-5" />
            </div>
            <div>
              <h2 class="font-semibold text-slate-900">{{ item.title }}</h2>
              <p class="mt-1 text-sm leading-6 text-slate-600">{{ item.desc }}</p>
            </div>
          </div>
        </div>
      </div>

      <div class="mt-8 flex flex-col gap-3 sm:flex-row">
        <Button as-child class="h-12 rounded-full px-6 text-base">
          <router-link :to="{ path: '/', hash: '#launch' }">
            打开工作台
            <ArrowRight />
          </router-link>
        </Button>

        <Button as-child variant="outline" class="h-12 rounded-full border-slate-200 bg-white px-6 text-base">
          <router-link to="/">
            <Home />
            返回首页
          </router-link>
        </Button>
      </div>
    </div>
  </div>
</template>
