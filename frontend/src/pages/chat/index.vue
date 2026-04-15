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
import ServiceStatus from '@/components/ServiceStatus.vue'
import { CircleEllipsis } from 'lucide-vue-next'

const isMoreDetailOpen = ref(false)
</script>

<template>
  <SidebarProvider>
    <MoreDetail v-model="isMoreDetailOpen" />
    <AppSidebar variant="inset" collapsible="icon" />

    <SidebarInset class="bg-transparent">
      <div class="page-shell">
        <header class="sticky top-0 z-20 border-b border-white/50 bg-[rgba(247,242,235,0.72)] backdrop-blur-2xl">
          <div class="mx-auto flex w-full max-w-7xl flex-col gap-4 px-4 py-4 sm:px-6 lg:flex-row lg:items-center lg:justify-between lg:px-8">
            <div class="flex items-center gap-3">
              <SidebarTrigger class="-ml-1 h-10 w-10 rounded-full border border-white/70 bg-white/80 text-slate-600 shadow-sm hover:bg-white" />
              <div>
                <p class="text-xs font-semibold uppercase tracking-[0.32em] text-slate-400">Workspace Launch</p>
                <h1 class="font-display text-xl font-bold text-slate-900">任务启动工作台</h1>
              </div>
            </div>

            <div class="flex flex-wrap items-center gap-2">
              <ServiceStatus />
              <Button variant="outline" class="h-10 rounded-full border-slate-200 bg-white px-4 text-slate-700 hover:bg-slate-50" @click="isMoreDetailOpen = true">
                <CircleEllipsis />
                更多
              </Button>
            </div>
          </div>
        </header>

        <div class="app-container space-y-6 pt-6 md:pt-8">
          <section>
            <UserStepper />
          </section>
        </div>
      </div>
    </SidebarInset>
  </SidebarProvider>
</template>
