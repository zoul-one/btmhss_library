<script setup>
import { computed, ref, watch } from 'vue'
import { Badge, Button, ErrorMessage, Select, Skeleton, Switch, TextInput, useCall } from 'frappe-ui'
import AppHeader from '@/components/AppHeader.vue'
import BookCover from '@/components/BookCover.vue'
import EmptyState from '@/components/EmptyState.vue'
import { errorText, method } from '@/utils'

const PAGE = 24
const query = ref('')
const category = ref('')
const availableOnly = ref(false)
const limit = ref(PAGE)

const categories = useCall({ url: method('get_categories'), cacheKey: 'library-categories' })
const categoryOptions = computed(() => [
  { label: 'All categories', value: '' },
  ...(categories.data || []).map((c) => ({
    label: c.parent_category ? `${c.parent_category} › ${c.name}` : c.name,
    value: c.name,
  })),
])

const books = useCall({
  url: method('search_catalogue'),
  params: () => ({
    query: query.value,
    category: category.value,
    available_only: availableOnly.value ? 1 : 0,
    limit: limit.value,
  }),
})
watch([query, category, availableOnly], () => {
  limit.value = PAGE
  books.reload()
})
watch(limit, () => books.reload())

const list = computed(() => books.data || [])
const canLoadMore = computed(() => list.value.length >= limit.value)
</script>

<template>
  <AppHeader title="Catalogue" />

  <div class="mx-auto w-full max-w-6xl px-3 pb-24 pt-5 sm:px-5">
    <div class="flex flex-col gap-3 sm:flex-row sm:items-center">
      <TextInput
        v-model="query"
        :debounce="300"
        size="md"
        type="search"
        placeholder="Search by title, author, ISBN or accession number"
        class="sm:flex-1"
      >
        <template #prefix><span class="lucide-search size-4 text-ink-gray-5" aria-hidden="true" /></template>
      </TextInput>
      <div class="flex items-center gap-3">
        <Select v-model="category" :options="categoryOptions" size="md" class="w-full sm:w-60" />
        <Switch v-model="availableOnly" label="On shelf" class="shrink-0" />
      </div>
    </div>

    <ErrorMessage v-if="books.error" class="mt-4" :message="errorText(books.error)" />

    <div v-if="books.loading && !books.data" class="mt-6 grid grid-cols-2 gap-x-4 gap-y-6 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 xl:grid-cols-6">
      <div v-for="n in 10" :key="n">
        <Skeleton class="aspect-[2/3] w-full rounded-4" />
        <Skeleton class="mt-2 h-4 w-3/4" />
      </div>
    </div>

    <EmptyState
      v-else-if="!list.length"
      icon="lucide-search-x"
      title="No books found"
      description="Try a shorter search, another category, or switch off 'On shelf'."
    />

    <div v-else class="mt-6 grid grid-cols-2 gap-x-4 gap-y-7 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 xl:grid-cols-6">
      <RouterLink
        v-for="book in list"
        :key="book.name"
        :to="{ name: 'Book', params: { name: book.name } }"
        class="group flex flex-col rounded-6 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-outline-gray-3"
      >
        <BookCover
          :title="book.title"
          :author="book.author"
          :image="book.cover_image"
          class="transition group-hover:-translate-y-1 group-hover:shadow-lg"
        />
        <p class="mt-2.5 line-clamp-2 text-base-medium text-ink-gray-8">{{ book.title }}</p>
        <p class="mt-0.5 truncate text-sm text-ink-gray-5">{{ book.author }}</p>
        <div class="mt-2">
          <Badge
            v-if="book.available_copies > 0"
            theme="green"
            :label="`${book.available_copies} on shelf`"
          />
          <Badge v-else theme="amber" label="All on loan" />
        </div>
      </RouterLink>
    </div>

    <div v-if="list.length && canLoadMore" class="mt-8 flex justify-center">
      <Button label="Show more books" :loading="books.loading" @click="limit += PAGE" />
    </div>
  </div>
</template>
