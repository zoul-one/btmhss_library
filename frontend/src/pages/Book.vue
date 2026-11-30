<script setup>
import { computed } from 'vue'
import DOMPurify from 'dompurify'
import { Alert, Badge, Button, ErrorMessage, Skeleton, toast, useCall } from 'frappe-ui'
import AppHeader from '@/components/AppHeader.vue'
import BookCover from '@/components/BookCover.vue'
import { session } from '@/session'
import { errorText, method } from '@/utils'

const props = defineProps({ name: { type: String, required: true } })

const book = useCall({ url: method('get_book'), params: () => ({ name: props.name }) })
const b = computed(() => book.data)
const description = computed(() => (b.value?.description ? DOMPurify.sanitize(b.value.description) : ''))

const facts = computed(() =>
  [
    ['ISBN', b.value?.isbn],
    ['Publisher', b.value?.publisher],
    ['Edition', b.value?.edition],
    ['Published', b.value?.publication_year],
    ['Pages', b.value?.pages],
    ['Language', b.value?.language],
    ['Borrowed', b.value ? `${b.value.times_borrowed} time${b.value.times_borrowed === 1 ? '' : 's'}` : null],
  ].filter(([, value]) => value),
)

const location = computed(() => {
  const s = b.value?.shelf
  if (!s || !(s.shelf_number || s.rack_number)) return ''
  return [s.shelf_number && `Shelf ${s.shelf_number}`, s.rack_number && `Rack ${s.rack_number}`].filter(Boolean).join(' · ')
})

const reserve = useCall({ url: method('reserve_book'), method: 'POST', immediate: false })
async function reserveBook() {
  await reserve.submit({ book: props.name })
  if (reserve.error) return toast.error(errorText(reserve.error))
  toast.success('Book reserved', { description: "We'll keep the next returned copy for you." })
  book.reload()
}

const cancel = useCall({ url: method('cancel_reservation'), method: 'POST', immediate: false })
async function cancelReservation() {
  await cancel.submit({ name: b.value.my_reservation })
  if (cancel.error) return toast.error(errorText(cancel.error))
  toast.success('Reservation cancelled')
  book.reload()
}
</script>

<template>
  <AppHeader :title="b?.title || 'Book'" :back="{ name: 'Catalogue' }" />

  <div class="mx-auto w-full max-w-4xl px-3 pb-24 pt-6 sm:px-5">
    <ErrorMessage v-if="book.error" :message="errorText(book.error)" />

    <div v-else-if="!b" class="flex flex-col gap-6 sm:flex-row">
      <Skeleton class="aspect-[2/3] w-40 rounded-5" />
      <div class="flex-1 space-y-3">
        <Skeleton class="h-8 w-3/4" />
        <Skeleton class="h-5 w-1/3" />
        <Skeleton class="h-24 w-full" />
      </div>
    </div>

    <div v-else class="flex flex-col gap-8 sm:flex-row">
      <div class="flex justify-center sm:block">
        <BookCover :title="b.title" :author="b.author" :image="b.cover_image" size="lg" class="shadow-xl" />
      </div>

      <div class="min-w-0 flex-1">
        <div class="flex flex-wrap gap-2">
          <Badge :label="b.category" theme="gray" />
          <Badge v-if="b.sub_category" :label="b.sub_category" theme="gray" variant="outline" />
        </div>
        <h1 class="mt-3 text-4xl-semibold text-ink-gray-9">{{ b.title }}</h1>
        <p class="mt-2 text-lg text-ink-gray-6">
          {{ b.author }}<span v-if="b.co_author" class="text-ink-gray-5"> with {{ b.co_author }}</span>
        </p>

        <div class="mt-6 rounded-6 border bg-surface-gray-1 p-4">
          <div class="flex flex-wrap items-center justify-between gap-3">
            <div>
              <p class="text-base-medium" :class="b.available_copies ? 'text-ink-green-6' : 'text-ink-amber-6'">
                {{ b.available_copies ? `${b.available_copies} of ${b.total_copies} copies on the shelf` : 'All copies are on loan' }}
              </p>
              <p class="mt-1 text-sm text-ink-gray-5">
                <template v-if="b.on_loan_to_me">You have this book at home.</template>
                <template v-else-if="b.available_copies">Collect it at the library desk{{ location ? ` (${location})` : '' }}.</template>
                <template v-else-if="b.my_reservation">You're on the waiting list for the next copy.</template>
                <template v-else>Reserve it and the next returned copy is kept for you.</template>
              </p>
            </div>
            <template v-if="session.member && !b.on_loan_to_me && !b.available_copies">
              <Button v-if="b.my_reservation" label="Cancel reservation" :loading="cancel.loading" @click="cancelReservation" />
              <Button v-else variant="solid" icon-left="lucide-bookmark" label="Reserve" :loading="reserve.loading" @click="reserveBook" />
            </template>
          </div>
        </div>

        <div v-if="description" class="prose-sm mt-6 text-p-base text-ink-gray-7" v-html="description" />

        <dl class="mt-6 grid grid-cols-2 gap-x-6 gap-y-4 border-t pt-5 sm:grid-cols-3">
          <div v-for="[label, value] in facts" :key="label">
            <dt class="text-sm text-ink-gray-5">{{ label }}</dt>
            <dd class="mt-1 text-base text-ink-gray-8">{{ value }}</dd>
          </div>
        </dl>

        <Alert
          v-if="!session.member"
          class="mt-6"
          theme="blue"
          title="Library staff view"
          description="Reservations are made by members from their own account."
        />
      </div>
    </div>
  </div>
</template>
