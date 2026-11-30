<script setup>
import { computed, ref } from 'vue'
import { Badge, ErrorMessage, Skeleton, TabButtons, useCall } from 'frappe-ui'
import { List, ListCell, ListHeader, ListHeaderCell, ListRow, ListRows } from 'frappe-ui/list'
import AppHeader from '@/components/AppHeader.vue'
import BookCover from '@/components/BookCover.vue'
import EmptyState from '@/components/EmptyState.vue'
import { dueStatus, errorText, formatDate, method, money, statusTheme } from '@/utils'

const library = useCall({ url: method('get_my_library') })
const tab = ref('all')
const tabs = [
  { value: 'all', label: 'All' },
  { value: 'current', label: 'With me' },
  { value: 'returned', label: 'Returned' },
]

const rows = computed(() => {
  const current = library.data?.current_loans || []
  const past = library.data?.history || []
  if (tab.value === 'current') return current
  if (tab.value === 'returned') return past
  return [...current, ...past]
})
const columns = {
  base: ['minmax(0,1fr)', '7.5rem'],
  md: ['minmax(0,1fr)', '7rem', '7rem', '9rem', '5rem'],
}
</script>

<template>
  <AppHeader title="Borrowing history" />

  <div class="mx-auto w-full max-w-4xl px-3 pb-24 pt-5 sm:px-5">
    <TabButtons v-model="tab" :options="tabs" />
    <ErrorMessage v-if="library.error" class="mt-4" :message="errorText(library.error)" />

    <div v-if="!library.data && !library.error" class="mt-5 space-y-3">
      <Skeleton v-for="n in 6" :key="n" class="h-12 w-full" />
    </div>

    <EmptyState v-else-if="!rows.length" icon="lucide-history" title="Nothing here yet" description="Books you borrow will appear in this list." />

    <List v-else class="-mx-3 mt-4 list-row-px-3" :columns="columns" :row-height="60">
      <ListHeader>
        <ListHeaderCell>Book</ListHeaderCell>
        <ListHeaderCell class="hidden md:flex">Issued</ListHeaderCell>
        <ListHeaderCell class="hidden md:flex">Due</ListHeaderCell>
        <ListHeaderCell>Status</ListHeaderCell>
        <ListHeaderCell class="hidden justify-end md:flex">Fine</ListHeaderCell>
      </ListHeader>
      <ListRows :items="rows" v-slot="{ item }">
        <ListRow>
          <ListCell>
            <div class="flex min-w-0 items-center gap-3">
              <BookCover :title="item.book_title" size="sm" class="!h-10 !w-7" />
              <div class="min-w-0">
                <p class="truncate text-base text-ink-gray-8">{{ item.book_title }}</p>
                <p class="truncate text-sm text-ink-gray-5 md:hidden">Issued {{ formatDate(item.issue_date) }}</p>
              </div>
            </div>
          </ListCell>
          <ListCell class="hidden text-ink-gray-7 md:flex">{{ formatDate(item.issue_date) }}</ListCell>
          <ListCell class="hidden text-ink-gray-7 md:flex">{{ formatDate(item.due_date) }}</ListCell>
          <ListCell>
            <Badge v-if="item.status === 'Issued'" :label="dueStatus(item.due_date).label" :theme="dueStatus(item.due_date).theme" />
            <Badge v-else-if="item.status === 'Returned'" :label="`Returned ${formatDate(item.return_date, false)}`" theme="gray" />
            <Badge v-else :label="item.status" :theme="statusTheme(item.status)" />
          </ListCell>
          <ListCell class="hidden justify-end tabular-nums md:flex" :class="item.fine_amount ? 'text-ink-red-6' : 'text-ink-gray-4'">
            {{ item.fine_amount ? money(item.fine_amount) : '—' }}
          </ListCell>
        </ListRow>
      </ListRows>
    </List>
  </div>
</template>
