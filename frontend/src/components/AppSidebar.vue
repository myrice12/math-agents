<script setup lang="ts">
import NavUser from './NavUser.vue'
import iconAsset from '@/assets/icon.png'
import {
  Sidebar,
  SidebarContent,
  SidebarFooter,
  SidebarHeader,
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
  type SidebarProps,
  SidebarRail,
} from '@/components/ui/sidebar'
import { KeyRound, Rocket } from 'lucide-vue-next'

const props = defineProps<SidebarProps>()

const navItems = [
  {
    title: '工作台',
    to: '/',
    icon: Rocket,
  },
  {
    title: '配置说明',
    to: '/login',
    icon: KeyRound,
  },
]
</script>

<template>
  <Sidebar v-bind="props">
    <SidebarHeader class="border-b border-white/10 px-4 py-4">
      <router-link to="/" class="flex items-center gap-3">
        <div class="flex h-12 w-12 items-center justify-center rounded-2xl border border-white/10 bg-white/[0.06] shadow-sm">
          <img :src="iconAsset" alt="math-agents" class="h-9 w-9 rounded-xl object-cover" />
        </div>
        <div class="min-w-0">
          <p class="truncate text-[11px] font-semibold uppercase tracking-[0.32em] text-white/35">Workspace</p>
          <div class="truncate font-display text-lg font-bold text-white">math-agents</div>
        </div>
      </router-link>
    </SidebarHeader>

    <SidebarContent class="px-3 py-4">
      <SidebarMenu class="gap-2">
        <SidebarMenuItem v-for="item in navItems" :key="item.title">
          <SidebarMenuButton
            as-child
            class="h-11 rounded-2xl border border-transparent bg-white/[0.02] px-3 text-white/75 hover:bg-white/[0.06] hover:text-white data-[active=true]:border-white/10 data-[active=true]:bg-white/[0.08] data-[active=true]:text-white"
          >
            <router-link :to="item.to" class="flex items-center gap-3">
              <div class="flex h-8 w-8 items-center justify-center rounded-xl bg-white/[0.08] text-white/70">
                <component :is="item.icon" class="h-4 w-4" />
              </div>
              <span class="font-medium">{{ item.title }}</span>
            </router-link>
          </SidebarMenuButton>
        </SidebarMenuItem>
      </SidebarMenu>
    </SidebarContent>

    <SidebarRail />

    <SidebarFooter class="border-t border-white/10 px-3 py-3">
      <NavUser />
    </SidebarFooter>
  </Sidebar>
</template>
