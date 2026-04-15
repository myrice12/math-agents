<script setup lang="ts">
import AppSidebar from '@/components/AppSidebar.vue'
import UserStepper from '@/components/UserStepper.vue'
import { ref } from 'vue'
import {
  SidebarInset,
  SidebarProvider,
  SidebarTrigger,
} from '@/components/ui/sidebar'
import MoreDetail from '@/pages/chat/components/MoreDetail.vue'
import Button from '@/components/ui/button/Button.vue'
import iconAsset from '@/assets/icon.png'
import {
  ArrowRight,
  CircleEllipsis,
  Sparkles,
} from 'lucide-vue-next'

const isMoreDetailOpen = ref(false)

const quickSignals = [
  '输入题面',
  '上传附件',
  '持续工作台',
]
</script>

<template>
  <SidebarProvider>
    <MoreDetail v-model="isMoreDetailOpen" />
    <AppSidebar variant="inset" collapsible="icon" />

    <SidebarInset class="bg-transparent">
      <div class="page-shell">
        <header class="sticky top-0 z-20 border-b border-sky-100/60 bg-[rgba(242,248,255,0.82)] backdrop-blur-2xl">
          <div class="mx-auto flex w-full max-w-7xl flex-col gap-4 px-4 py-4 sm:px-6 lg:flex-row lg:items-center lg:justify-between lg:px-8">
            <div class="flex items-center gap-3">
              <SidebarTrigger class="-ml-1 h-10 w-10 rounded-full border border-white/80 bg-white/80 text-slate-600 shadow-sm hover:bg-white" />
              <router-link to="/" class="flex items-center gap-3">
                <div class="flex h-11 w-11 items-center justify-center rounded-2xl border border-white/80 bg-white/90 shadow-sm">
                  <img :src="iconAsset" alt="math-agents" class="h-8 w-8 rounded-xl object-cover" />
                </div>
                <div>
                  <p class="text-xs font-semibold uppercase tracking-[0.3em] text-slate-400">Unified Workspace</p>
                  <h1 class="font-display text-xl font-bold text-slate-900">math-agents</h1>
                </div>
              </router-link>
            </div>

            <div class="flex flex-wrap items-center gap-2">
              <Button variant="outline" class="h-10 rounded-full border-sky-100 bg-white px-4 text-slate-700 hover:bg-sky-50" as-child>
                <router-link to="/login">配置说明</router-link>
              </Button>
              <Button variant="outline" class="h-10 rounded-full border-sky-100 bg-white px-4 text-slate-700 hover:bg-sky-50" @click="isMoreDetailOpen = true">
                <CircleEllipsis />
                更多
              </Button>
            </div>
          </div>
        </header>

        <div class="app-container space-y-6 pt-6 md:pt-8">
          <section class="tech-panel signal-beam px-6 py-10 text-white md:px-8 md:py-14">
            <div class="mx-auto max-w-4xl text-center">
              <div class="section-label border-white/10 bg-white/10 text-white/75">
                <Sparkles class="h-3.5 w-3.5" />
                math-agents
              </div>

              <h2 class="mt-6 font-display text-4xl font-bold tracking-tight text-white md:text-6xl">
                更干净的数学建模工作台。
                <span class="block neon-text">从题目到结果，一页完成。</span>
              </h2>
              <p class="mx-auto mt-5 max-w-2xl text-balance text-base leading-7 text-white/70 md:text-lg">
                粘贴题面，上传附件，然后直接进入持续运行的 workspace。
              </p>

              <div class="mt-8 flex flex-col justify-center gap-3 sm:flex-row">
                <Button as-child class="h-12 rounded-full px-6 text-base shadow-[0_18px_40px_rgba(59,130,246,0.28)]">
                  <a href="#launch">
                    开始任务
                    <ArrowRight />
                  </a>
                </Button>
                <Button as-child variant="outline" class="h-12 rounded-full border-white/20 bg-white/10 px-6 text-base text-white hover:bg-white/15 hover:text-white">
                  <router-link to="/login">配置说明</router-link>
                </Button>
              </div>
            </div>

            <div class="mx-auto mt-10 max-w-5xl border-t border-white/10 pt-6">
              <div class="grid gap-3 md:grid-cols-3">
                <div
                  v-for="item in quickSignals"
                  :key="item"
                  class="flex items-center justify-center gap-3 text-sm font-medium text-white/72"
                >
                  <span class="h-1.5 w-1.5 rounded-full bg-sky-300/90" />
                  <span>{{ item }}</span>
                </div>
              </div>
            </div>
          </section>

          <section id="launch" class="pt-1">
            <UserStepper />
          </section>
        </div>
      </div>
    </SidebarInset>
  </SidebarProvider>
</template>
