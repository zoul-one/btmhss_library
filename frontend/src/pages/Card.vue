<script setup>
import { computed } from 'vue'
import { Button, ErrorMessage, Skeleton, useCall } from 'frappe-ui'
import AppHeader from '@/components/AppHeader.vue'
import MembershipCard from '@/components/MembershipCard.vue'
import { errorText, formatDate, method } from '@/utils'
import { useScreen } from '@/composables/useScreen'

const { isDesktop } = useScreen()

const card = useCall({ url: method('get_my_card') })
const c = computed(() => card.data)
</script>

<template>
  <AppHeader title="My membership card">
    <Button v-if="c && isDesktop" variant="solid" icon-left="lucide-download" label="Download PDF" :href="c.pdf_url" />
    <Button v-else-if="c" variant="ghost" icon="lucide-download" aria-label="Download PDF" :href="c.pdf_url" />
  </AppHeader>

  <div class="mx-auto w-full max-w-xl space-y-6 px-3 pb-24 pt-6 sm:px-5">
    <ErrorMessage v-if="card.error" :message="errorText(card.error)" />
    <Skeleton v-if="!c && !card.error" class="h-56 w-full rounded-7" />

    <template v-if="c">
      <MembershipCard :member="c" />

      <div class="flex flex-col items-center gap-3 rounded-7 border bg-surface-base p-6 text-center">
        <img v-if="c.qr" :src="c.qr" alt="QR code of your membership ID" class="size-52 rounded-4 bg-white p-2" />
        <p class="font-mono text-2xl-semibold tabular-nums text-ink-gray-9">{{ c.name }}</p>
        <p class="max-w-sm text-p-sm text-ink-gray-5">
          Show this screen at the library desk. The librarian can scan the code or type your ID.
        </p>
      </div>

      <dl class="grid grid-cols-2 gap-4 rounded-6 bg-surface-gray-1 p-4">
        <div>
          <dt class="text-sm text-ink-gray-5">Member since</dt>
          <dd class="mt-1 text-base text-ink-gray-8">{{ formatDate(c.joining_date) }}</dd>
        </div>
        <div>
          <dt class="text-sm text-ink-gray-5">Valid until</dt>
          <dd class="mt-1 text-base text-ink-gray-8">{{ c.valid_until ? formatDate(c.valid_until) : 'While studying at BTMHSS' }}</dd>
        </div>
      </dl>
    </template>
  </div>
</template>
