<script setup>
import { PageHeader, PageHeaderBackButton, PageHeaderMobile, PageHeaderMobileTitle, PageHeaderTitle } from 'frappe-ui'
import { useScreen } from '@/composables/useScreen'

defineProps({
  title: { type: String, required: true },
  back: { type: Object, default: null },
})
const { isDesktop } = useScreen()
</script>

<template>
  <PageHeader v-if="isDesktop">
    <PageHeaderBackButton v-if="back" :fallback-route="back" />
    <PageHeaderTitle :title="title" />
    <div class="ml-auto flex items-center gap-2"><slot /></div>
  </PageHeader>
  <PageHeaderMobile v-else>
    <template v-if="back" #prefix>
      <PageHeaderBackButton :fallback-route="back" />
    </template>
    <PageHeaderMobileTitle :title="title" />
    <template #suffix><slot /></template>
  </PageHeaderMobile>
</template>
