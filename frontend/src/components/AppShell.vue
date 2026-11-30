<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import {
  Avatar,
  DesktopShell,
  MobileNav,
  MobileNavItem,
  MobileShell,
  ScrollArea,
  Sidebar,
  SidebarHeader,
  SidebarItem,
  SidebarSection,
  useColorScheme,
} from 'frappe-ui'
import { useScreen } from '@/composables/useScreen'
import { logout, session } from '@/session'
import AppFooter from './AppFooter.vue'
import LibraryBanner from './LibraryBanner.vue'

const { isDesktop } = useScreen()
const route = useRoute()
const bare = computed(() => route.meta.bare || session.is_guest)
const { toggleColorScheme, resolvedColorScheme } = useColorScheme()
const logo = '/assets/btmhss_library/images/btmhss_library_logo.svg'

const memberItems = [
  { label: 'Home', icon: 'lucide-house', route: { name: 'Home' } },
  { label: 'Catalogue', icon: 'lucide-library', route: { name: 'Catalogue' } },
  { label: 'History', icon: 'lucide-history', route: { name: 'History' } },
  { label: 'Fines', icon: 'lucide-receipt-indian-rupee', route: { name: 'Fines' } },
  { label: 'My card', icon: 'lucide-id-card', route: { name: 'Card' } },
  { label: 'Profile', icon: 'lucide-user-round', route: { name: 'Profile' } },
]

const staffItems = computed(() =>
  [
    session.can_issue && { label: 'Library desk', icon: 'lucide-scan-barcode', route: { name: 'Desk' } },
    session.can_view_dashboard && { label: 'Dashboard', icon: 'lucide-chart-column', route: { name: 'Dashboard' } },
    !session.member && { label: 'Catalogue', icon: 'lucide-library', route: { name: 'Catalogue' } },
    session.has_desk_access && { label: 'Records', icon: 'lucide-table-2', href: '/desk/btmhss-library' },
  ].filter(Boolean),
)

const mobileItems = computed(() => {
  if (session.member) {
    const items = memberItems.filter((i) => !['Fines', 'My card'].includes(i.label))
    if (session.can_issue) items.splice(2, 1, staffItems.value[0])
    return items
  }
  return [...staffItems.value.filter((i) => i.route), { label: 'Account', icon: 'lucide-user-round', action: 'menu' }]
})

const menuItems = computed(() => [
  session.has_desk_access && {
    label: 'Open Frappe desk',
    icon: 'lucide-layout-grid',
    onClick: () => (window.location.href = '/desk/btmhss-library'),
  },
  {
    label: resolvedColorScheme.value === 'dark' ? 'Light mode' : 'Dark mode',
    icon: resolvedColorScheme.value === 'dark' ? 'lucide-sun' : 'lucide-moon',
    onClick: toggleColorScheme,
  },
  { label: 'Log out', icon: 'lucide-log-out', onClick: logout },
].filter(Boolean))
</script>

<template>
  <div class="h-screen w-full bg-surface-base text-ink-gray-8">
    <div v-if="bare" class="h-full overflow-y-auto bg-surface-gray-1">
      <RouterView :key="$route.fullPath" />
      <AppFooter class="-mt-16" />
    </div>
    <DesktopShell v-else-if="isDesktop">
      <template #sidebar>
        <Sidebar width="15rem" class="border-r">
          <SidebarHeader
            :title="session.library_name || 'BTMHSS Library'"
            :subtitle="session.full_name"
            :logo="logo"
            :menu-items="menuItems"
          />
          <RouterLink :to="{ name: session.member ? 'Home' : 'Catalogue' }" class="mx-2 mb-1 mt-0.5 block" aria-label="Home">
            <LibraryBanner variant="sidebar" />
          </RouterLink>
          <ScrollArea class="min-h-0 flex-1" viewport-class="px-2 pt-0.5 pb-10">
            <SidebarSection v-if="session.member" label="My library">
              <div class="space-y-0.5">
                <SidebarItem v-for="item in memberItems" :key="item.label" v-bind="item" />
              </div>
            </SidebarSection>
            <SidebarSection v-if="staffItems.length" label="Library staff">
              <div class="space-y-0.5">
                <SidebarItem v-for="item in staffItems" :key="item.label" v-bind="item" />
              </div>
            </SidebarSection>
          </ScrollArea>
          <AppFooter variant="sidebar" />
        </Sidebar>
      </template>
      <RouterView :key="$route.fullPath" />
    </DesktopShell>

    <MobileShell v-else>
      <RouterView :key="$route.fullPath" />
      <AppFooter class="-mt-16" />
      <template #nav>
        <MobileNav>
          <template v-for="item in mobileItems" :key="item.label">
            <MobileNavItem v-if="item.route" :label="item.label" :icon="item.icon" :route="item.route" />
            <MobileNavItem v-else :label="item.label" :route="{ name: 'Profile' }">
              <Avatar :label="session.full_name" :image="session.user_image" size="sm" />
            </MobileNavItem>
          </template>
        </MobileNav>
      </template>
    </MobileShell>
  </div>
</template>
