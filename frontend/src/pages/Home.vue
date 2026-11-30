<script setup>
import { computed, ref } from 'vue'
import { Alert, Badge, Button, ErrorMessage, Skeleton, toast, useCall } from 'frappe-ui'
import AppHeader from '@/components/AppHeader.vue'
import BookCover from '@/components/BookCover.vue'
import EmptyState from '@/components/EmptyState.vue'
import LoanItem from '@/components/LoanItem.vue'
import MembershipCard from '@/components/MembershipCard.vue'
import LibraryBanner from '@/components/LibraryBanner.vue'
import { daysUntil, errorText, formatDate, method, money } from '@/utils'
import { useScreen } from '@/composables/useScreen'

const { isDesktop } = useScreen()

const library = useCall({ url: method('get_my_library') })
const data = computed(() => library.data)

const greeting = computed(() => {
  const hour = new Date().getHours()
  return hour < 12 ? 'Good morning' : hour < 17 ? 'Good afternoon' : 'Good evening'
})
const firstName = computed(() => data.value?.member.full_name?.split(' ')[0] || '')
const overdue = computed(() => (data.value?.current_loans || []).filter((l) => daysUntil(l.due_date) < 0))
const expiresSoon = computed(() => {
  const until = data.value?.member.valid_until
  return until && daysUntil(until) >= 0 && daysUntil(until) <= 30
})

const renewing = ref(null)
const renew = useCall({ url: method('request_renewal'), method: 'POST', immediate: false })
async function requestRenewal(loan) {
  renewing.value = loan.name
  await renew.submit({ book_loan: loan.name })
  renewing.value = null
  if (renew.error) return toast.error(errorText(renew.error))
  toast.success('Renewal requested', { description: 'The librarian will approve it and email you.' })
  library.reload()
}

const cancel = useCall({ url: method('cancel_reservation'), method: 'POST', immediate: false })
async function cancelReservation(name) {
  await cancel.submit({ name })
  if (cancel.error) return toast.error(errorText(cancel.error))
  toast.success('Reservation cancelled')
  library.reload()
}
</script>

<template>
  <AppHeader title="My library">
    <Button v-if="isDesktop" variant="solid" icon-left="lucide-search" label="Find a book" :route="{ name: 'Catalogue' }" />
    <Button v-else variant="ghost" icon="lucide-search" aria-label="Find a book" :route="{ name: 'Catalogue' }" />
  </AppHeader>

  <div class="mx-auto w-full max-w-4xl space-y-8 px-3 pb-24 pt-5 sm:px-5">
    <ErrorMessage v-if="library.error" :message="errorText(library.error)" />

    <template v-if="!data">
      <Skeleton class="h-8 w-64" />
      <Skeleton class="h-52 w-full rounded-7" />
      <Skeleton class="h-40 w-full" />
    </template>

    <template v-else>
      <LibraryBanner />
      <div>
        <h1 class="text-3xl-semibold text-ink-gray-9">{{ greeting }}, {{ firstName }}</h1>
        <p class="mt-1.5 text-p-base text-ink-gray-5">
          <template v-if="data.current_loans.length">
            You have {{ data.current_loans.length }} book{{ data.current_loans.length > 1 ? 's' : '' }} at home.
          </template>
          <template v-else>No books on loan. Time to pick your next read?</template>
        </p>
      </div>

      <div class="grid gap-4 lg:grid-cols-[minmax(0,1.3fr)_minmax(0,1fr)]">
        <MembershipCard :member="data.member" />
        <div class="grid grid-cols-3 gap-3 lg:grid-cols-1">
          <RouterLink :to="{ name: 'History' }" class="rounded-6 border bg-surface-base p-4 transition hover:bg-surface-gray-1">
            <p class="text-sm text-ink-gray-5">On loan</p>
            <p class="mt-1 text-2xl-semibold text-ink-gray-9 tabular-nums">{{ data.current_loans.length }}</p>
          </RouterLink>
          <RouterLink :to="{ name: 'Fines' }" class="rounded-6 border bg-surface-base p-4 transition hover:bg-surface-gray-1">
            <p class="text-sm text-ink-gray-5">Unpaid fines</p>
            <p class="mt-1 text-2xl-semibold tabular-nums" :class="data.outstanding_total ? 'text-ink-red-6' : 'text-ink-gray-9'">
              {{ money(data.outstanding_total) }}
            </p>
          </RouterLink>
          <div class="rounded-6 border bg-surface-base p-4">
            <p class="text-sm text-ink-gray-5">Books read</p>
            <p class="mt-1 text-2xl-semibold text-ink-gray-9 tabular-nums">{{ data.history.length }}</p>
          </div>
        </div>
      </div>

      <div class="space-y-3">
        <Alert
          v-if="overdue.length"
          theme="red"
          :title="`${overdue.length} book${overdue.length > 1 ? 's are' : ' is'} overdue`"
          description="A fine is added every day until the book is returned. Please return it at the library desk."
        />
        <Alert
          v-if="expiresSoon"
          theme="amber"
          :title="`Your membership ends on ${formatDate(data.member.valid_until)}`"
          :description="data.member.renewal_fee
            ? `Renew it at the library desk to keep borrowing. Renewal fee: ${money(data.member.renewal_fee)}.`
            : 'Renew it at the library desk to keep borrowing.'"
        />
      </div>

      <section>
        <h2 class="text-lg-semibold text-ink-gray-8">Books with me</h2>
        <div v-if="data.current_loans.length" class="mt-2 divide-y divide-outline-gray-1">
          <LoanItem
            v-for="loan in data.current_loans"
            :key="loan.name"
            :loan="loan"
            :renew-pending="data.pending_renewals.includes(loan.name)"
            :renewing="renewing === loan.name"
            @renew="requestRenewal"
          />
        </div>
        <EmptyState v-else icon="lucide-book-open" title="No books on loan" description="Browse the catalogue and collect a book at the library desk.">
          <Button label="Browse catalogue" :route="{ name: 'Catalogue' }" class="mt-1" />
        </EmptyState>
      </section>

      <section v-if="data.reservations.length">
        <h2 class="text-lg-semibold text-ink-gray-8">Reserved for me</h2>
        <div class="mt-2 divide-y divide-outline-gray-1">
          <div v-for="r in data.reservations" :key="r.name" class="flex items-center gap-3 py-3">
            <BookCover :title="r.book_title" size="sm" />
            <RouterLink :to="{ name: 'Book', params: { name: r.book } }" class="min-w-0 flex-1">
              <p class="truncate text-base-medium">{{ r.book_title }}</p>
              <p class="mt-1 text-sm text-ink-gray-5">Reserved {{ formatDate(r.reservation_date) }}</p>
            </RouterLink>
            <Badge label="Waiting" theme="blue" />
            <Button variant="ghost" label="Cancel" @click="cancelReservation(r.name)" />
          </div>
        </div>
      </section>

      <section v-if="data.recommendations.length">
        <div class="flex items-baseline justify-between">
          <h2 class="text-lg-semibold text-ink-gray-8">Recommended for you</h2>
          <RouterLink :to="{ name: 'Profile' }" class="text-sm text-ink-blue-link">Tune my interests</RouterLink>
        </div>
        <div class="mt-3 grid grid-cols-3 gap-4 sm:grid-cols-4 lg:grid-cols-6">
          <RouterLink
            v-for="book in data.recommendations"
            :key="book.name"
            :to="{ name: 'Book', params: { name: book.name } }"
            class="group"
          >
            <BookCover :title="book.title" :author="book.author" class="transition group-hover:-translate-y-0.5 group-hover:shadow-md" />
            <p class="mt-2 line-clamp-2 text-sm-medium text-ink-gray-8">{{ book.title }}</p>
            <p class="mt-0.5 truncate text-xs text-ink-gray-5">{{ book.author }}</p>
          </RouterLink>
        </div>
      </section>
    </template>
  </div>
</template>
