<script setup>
import { computed } from 'vue'

const props = defineProps({
  title: { type: String, default: '' },
  author: { type: String, default: '' },
  image: { type: String, default: '' },
  size: { type: String, default: 'md' }, // sm | md | lg
})

const COLOURS = ['teal', 'amber', 'blue', 'violet', 'red', 'green']
const colour = computed(() => {
  let hash = 0
  for (const ch of props.title) hash = (hash * 31 + ch.charCodeAt(0)) >>> 0
  return `cover-${COLOURS[hash % COLOURS.length]}`
})
const sizeClass = computed(
  () => ({ sm: 'w-10 h-14 rounded-2', md: 'w-full aspect-[2/3] rounded-4', lg: 'w-40 aspect-[2/3] rounded-5' })[props.size],
)
</script>

<template>
  <div class="relative shrink-0 overflow-hidden shadow-sm" :class="sizeClass">
    <img v-if="image" :src="image" :alt="title" class="size-full object-cover" loading="lazy" />
    <div v-else class="flex size-full flex-col justify-between p-[9%] text-white" :class="colour">
      <span class="absolute inset-y-0 left-[6%] w-px bg-white/25" aria-hidden="true" />
      <template v-if="size !== 'sm'">
        <p class="line-clamp-4 pl-[6%] font-semibold leading-tight" :class="size === 'lg' ? 'text-xl' : 'text-sm'">
          {{ title }}
        </p>
        <p class="line-clamp-2 pl-[6%] text-xs text-white/80">{{ author }}</p>
      </template>
      <span v-else class="lucide-book size-4 self-center my-auto text-white/90" aria-hidden="true" />
    </div>
  </div>
</template>
