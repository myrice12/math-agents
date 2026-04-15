<script setup lang="ts">
import iconAsset from '@/assets/icon.png'
import {
  Avatar,
  AvatarFallback,
  AvatarImage,
} from '@/components/ui/avatar'

import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuGroup,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu'
import {
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
  useSidebar,
} from '@/components/ui/sidebar'
import { ChevronsUpDown, KeyRound } from 'lucide-vue-next'
import { ref } from 'vue'
import ApiKeyDialog from '@/pages/chat/components/ApiDialog.vue'

const props = defineProps({
  user: {
    type: Object,
    default: () => ({
      name: 'math-agents',
      email: 'team@math-agents.local',
      avatar: iconAsset,
    }),
  },
})

const { isMobile } = useSidebar()

// API Key 对话框控制
const isApiKeyDialogOpen = ref(false)

const openApiKeyDialog = () => {
  isApiKeyDialogOpen.value = true
}
</script>

<template>
  <SidebarMenu>
    <SidebarMenuItem>
      <DropdownMenu>
        <DropdownMenuTrigger as-child>
          <SidebarMenuButton
            size="lg"
            class="rounded-2xl border border-white/10 bg-white/[0.04] text-sidebar-foreground hover:bg-white/[0.08] data-[state=open]:bg-white/[0.08] data-[state=open]:text-sidebar-accent-foreground"
          >
            <Avatar class="h-8 w-8 rounded-lg">
              <AvatarImage :src="props.user.avatar" :alt="props.user.name" />
              <AvatarFallback class="rounded-lg">
                CN
              </AvatarFallback>
            </Avatar>
            <div class="grid flex-1 text-left text-sm leading-tight">
              <span class="truncate font-semibold">{{ props.user.name }}</span>
              <span class="truncate text-xs text-white/50">{{ props.user.email }}</span>
            </div>
            <ChevronsUpDown class="ml-auto size-4 text-white/40" />
          </SidebarMenuButton>
        </DropdownMenuTrigger>
        <DropdownMenuContent class="w-[--reka-dropdown-menu-trigger-width] min-w-56 rounded-2xl border border-white/10 bg-[rgba(10,18,30,0.96)] text-white"
          :side="isMobile ? 'bottom' : 'right'" align="end" :side-offset="4">
          <DropdownMenuLabel class="p-0 font-normal">
            <div class="flex items-center gap-2 px-2 py-2 text-left text-sm">
              <Avatar class="h-8 w-8 rounded-lg">
                <AvatarImage :src="props.user.avatar" :alt="props.user.name" />
                <AvatarFallback class="rounded-lg">
                  CN
                </AvatarFallback>
              </Avatar>
              <div class="grid flex-1 text-left text-sm leading-tight">
                <span class="truncate font-semibold">{{ props.user.name }}</span>
                <span class="truncate text-xs text-white/55">{{ props.user.email }}</span>
                <span class="mt-1 truncate text-[11px] text-white/40">在这里配置模型凭证与工作台设置</span>
              </div>
            </div>
          </DropdownMenuLabel>
          <DropdownMenuSeparator class="bg-white/10" />
          <DropdownMenuGroup>
            <DropdownMenuItem class="cursor-pointer text-white/80 focus:bg-white/10 focus:text-white" @click="openApiKeyDialog">
              <KeyRound />
              配置 API Key
            </DropdownMenuItem>
          </DropdownMenuGroup>
        </DropdownMenuContent>
      </DropdownMenu>
    </SidebarMenuItem>
  </SidebarMenu>
  <ApiKeyDialog v-model:open="isApiKeyDialogOpen" />

</template>
