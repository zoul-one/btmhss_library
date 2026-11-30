<script setup>
import { computed } from 'vue'
import { ErrorMessage, useCall } from 'frappe-ui'
import { BarChart, DonutChart, NumberCard } from 'frappe-ui/charts'
import AppHeader from '@/components/AppHeader.vue'
import { errorText, method } from '@/utils'

const stats = useCall({ url: method('get_dashboard_stats') })
const charts = useCall({ url: method('get_dashboard_charts') })

const kpis = computed(() => {
  const s = stats.data || {}
  return [
    { title: 'Active members', value: s.active_members ?? null },
    { title: 'Copies in library', value: s.total_copies ?? null },
    { title: 'On loan now', value: s.issued_copies ?? null },
    { title: 'Overdue', value: s.overdue_loans ?? null, negativeIsBetter: true },
    { title: 'Unpaid fines', value: s.outstanding_fines ?? null, prefix: '₹' },
    { title: 'Renewals due (7 days)', value: s.renewals_due_7_days ?? null },
    { title: 'Renewal requests', value: s.pending_renewal_requests ?? null },
    { title: 'Book titles', value: s.total_titles ?? null },
  ]
})

const card = 'flex min-w-0 flex-col rounded-6 border border-outline-gray-1 bg-surface-base px-4 py-3'
const loading = computed(() => charts.loading && !charts.data)
</script>

<template>
  <AppHeader title="Dashboard">
    <a href="/desk/btmhss-library" class="text-sm text-ink-blue-link">All reports</a>
  </AppHeader>

  <div class="mx-auto w-full max-w-6xl space-y-6 px-3 pb-24 pt-5 sm:px-5">
    <ErrorMessage v-if="stats.error || charts.error" :message="errorText(stats.error || charts.error)" />

    <div class="grid grid-cols-2 gap-3 lg:grid-cols-4">
      <NumberCard v-for="k in kpis" :key="k.title" v-bind="k" :loading="stats.loading && !stats.data" />
    </div>

    <div class="grid grid-cols-1 gap-4 lg:grid-cols-3">
      <section :class="[card, 'h-80 lg:col-span-2']">
        <BarChart
          title="Books issued per month"
          subtitle="Last 12 months, by member category"
          :data="charts.data?.monthly || []"
          x="month"
          y="loans"
          split-by="member_category"
          stacked
          :loading="loading"
        />
      </section>
      <section :class="[card, 'h-80']">
        <DonutChart
          title="Active members"
          subtitle="By category"
          :data="charts.data?.members || []"
          category="category"
          value="members"
          :loading="loading"
        />
      </section>
      <section :class="[card, 'h-80 lg:col-span-3']">
        <BarChart
          title="Most read categories"
          subtitle="Loans in the last 12 months"
          :data="charts.data?.top_categories || []"
          x="category"
          y="loans"
          horizontal
          :loading="loading"
        />
      </section>
    </div>
  </div>
</template>
