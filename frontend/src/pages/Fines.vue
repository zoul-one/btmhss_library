<script setup>
import { computed } from 'vue'
import { Badge, ErrorMessage, Skeleton, useCall } from 'frappe-ui'
import { List, ListCell, ListHeader, ListHeaderCell, ListRow, ListRows } from 'frappe-ui/list'
import AppHeader from '@/components/AppHeader.vue'
import EmptyState from '@/components/EmptyState.vue'
import { errorText, formatDate, method, money, statusTheme } from '@/utils'

const fines = useCall({ url: method('get_my_fines') })
const d = computed(() => fines.data)
const columns = { base: ['minmax(0,1fr)', '5.5rem', '6rem'], md: ['minmax(0,1fr)', '6rem', '6rem', '6rem', '7rem'] }
</script>

<template>
  <AppHeader title="Fines" />

  <div class="mx-auto w-full max-w-4xl space-y-8 px-3 pb-24 pt-5 sm:px-5">
    <ErrorMessage v-if="fines.error" :message="errorText(fines.error)" />
    <Skeleton v-if="!d && !fines.error" class="h-32 w-full rounded-6" />

    <template v-if="d">
      <div
        class="flex flex-wrap items-center justify-between gap-4 rounded-6 border p-5"
        :class="d.outstanding_total ? 'border-outline-red-3 bg-surface-red-2' : 'bg-surface-gray-1'"
      >
        <div>
          <p class="text-sm" :class="d.outstanding_total ? 'text-ink-red-7' : 'text-ink-gray-5'">Outstanding</p>
          <p class="mt-1 text-5xl font-semibold tabular-nums" :class="d.outstanding_total ? 'text-ink-red-7' : 'text-ink-gray-9'">
            {{ money(d.outstanding_total) }}
          </p>
        </div>
        <p class="max-w-xs text-p-sm" :class="d.outstanding_total ? 'text-ink-red-7' : 'text-ink-gray-6'">
          <template v-if="d.outstanding_total">Please pay at the library desk. Fines are {{ money(d.fine_per_day) }} per book per day after the due date.</template>
          <template v-else>You're all clear. Return books by the due date to keep it that way.</template>
        </p>
      </div>

      <section>
        <h2 class="text-lg-semibold">All fines</h2>
        <EmptyState v-if="!d.fines.length" icon="lucide-smile" title="No fines, ever" />
        <List v-else class="-mx-3 mt-2 list-row-px-3" :columns="columns" :row-height="56">
          <ListHeader>
            <ListHeaderCell>Book</ListHeaderCell>
            <ListHeaderCell class="hidden md:flex">Days late</ListHeaderCell>
            <ListHeaderCell class="justify-end">Fine</ListHeaderCell>
            <ListHeaderCell class="hidden justify-end md:flex">Due now</ListHeaderCell>
            <ListHeaderCell class="justify-end">Status</ListHeaderCell>
          </ListHeader>
          <ListRows :items="d.fines" v-slot="{ item }">
            <ListRow>
              <ListCell>
                <div class="min-w-0">
                  <p class="truncate text-base text-ink-gray-8">{{ item.book_title }}</p>
                  <p class="text-sm text-ink-gray-5">{{ formatDate(item.creation) }}</p>
                </div>
              </ListCell>
              <ListCell class="hidden tabular-nums text-ink-gray-7 md:flex">{{ item.overdue_days }}</ListCell>
              <ListCell class="justify-end tabular-nums">{{ money(item.amount) }}</ListCell>
              <ListCell class="hidden justify-end tabular-nums md:flex" :class="item.outstanding_amount ? 'text-ink-red-6' : 'text-ink-gray-4'">
                {{ money(item.outstanding_amount) }}
              </ListCell>
              <ListCell class="justify-end"><Badge :label="item.status" :theme="statusTheme(item.status)" /></ListCell>
            </ListRow>
          </ListRows>
        </List>
      </section>

      <section v-if="d.payments.length">
        <h2 class="text-lg-semibold">Payments</h2>
        <div class="mt-2 divide-y divide-outline-gray-1">
          <div v-for="p in d.payments" :key="p.name" class="flex items-center justify-between py-3">
            <div>
              <p class="text-base text-ink-gray-8">Receipt {{ p.name }}</p>
              <p class="mt-1 text-sm text-ink-gray-5">{{ formatDate(p.payment_date) }} · {{ p.mode_of_payment }}</p>
            </div>
            <p class="text-base-medium tabular-nums text-ink-green-6">{{ money(p.amount) }}</p>
          </div>
        </div>
      </section>
    </template>
  </div>
</template>
