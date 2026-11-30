<script setup>
import { Badge, Button } from 'frappe-ui'
import BookCover from './BookCover.vue'
import { daysUntil, dueStatus, formatDate } from '@/utils'

defineProps({
  loan: { type: Object, required: true },
  renewPending: { type: Boolean, default: false },
  renewing: { type: Boolean, default: false },
})
defineEmits(['renew'])
</script>

<template>
  <div class="flex items-center gap-3 py-3">
    <BookCover :title="loan.book_title" size="sm" />
    <div class="min-w-0 flex-1">
      <p class="truncate text-base-medium text-ink-gray-8">{{ loan.book_title }}</p>
      <p class="mt-1 text-sm text-ink-gray-5">
        Issued {{ formatDate(loan.issue_date, false) }} · Due {{ formatDate(loan.due_date) }}
      </p>
    </div>
    <Badge :label="dueStatus(loan.due_date).label" :theme="dueStatus(loan.due_date).theme" class="hidden sm:inline-flex" />
    <Badge v-if="renewPending" label="Renewal requested" theme="blue" variant="outline" />
    <Button v-else-if="daysUntil(loan.due_date) >= 0" label="Renew" icon-left="lucide-refresh-cw" :loading="renewing" @click="$emit('renew', loan)" />
  </div>
</template>
