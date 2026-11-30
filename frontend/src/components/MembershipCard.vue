<script setup>
import { computed } from 'vue'
import { formatDate, daysUntil } from '@/utils'

const logo = '/assets/btmhss_library/images/btmhss_library_logo.svg'

const props = defineProps({ member: { type: Object, required: true } })
const expiring = computed(() => props.member.valid_until && daysUntil(props.member.valid_until) <= 30)
</script>

<template>
  <div class="relative overflow-hidden rounded-7 p-5 text-white shadow-lg sm:p-6" style="background: linear-gradient(135deg, #0b4a44 0%, #0f5e56 45%, #168a7d 100%)">
    <div class="pointer-events-none absolute -right-10 -top-16 size-56 rounded-full bg-white/5" aria-hidden="true" />
    <div class="pointer-events-none absolute -bottom-20 right-16 size-40 rounded-full bg-white/5" aria-hidden="true" />
    <div class="relative flex items-start justify-between gap-4">
      <div class="flex items-center gap-2.5">
        <img :src="logo" alt="" class="size-9 rounded-4 ring-1 ring-white/20" />
        <div>
          <p class="text-sm-semibold leading-tight">BTMHSS Library</p>
          <p class="text-xs text-white/70">Thurayur</p>
        </div>
      </div>
      <span
        class="rounded-full px-2.5 py-1 text-xs-medium"
        :class="member.status === 'Active' ? 'bg-white/15' : 'bg-red-500/80'"
      >{{ member.status }}</span>
    </div>
    <div class="relative mt-8">
      <p class="text-xs uppercase tracking-wider text-white/60">Membership ID</p>
      <p class="mt-1 font-mono text-3xl font-semibold tracking-wide tabular-nums">{{ member.name }}</p>
    </div>
    <div class="relative mt-5 flex flex-wrap items-end justify-between gap-x-6 gap-y-2">
      <div>
        <p class="text-lg-semibold">{{ member.full_name }}</p>
        <p class="text-sm text-white/75">{{ member.category || member.member_category }} member</p>
      </div>
      <div v-if="member.valid_until" class="text-right">
        <p class="text-xs text-white/60">Valid until</p>
        <p class="text-sm-medium" :class="expiring ? 'text-amber-200' : ''">{{ formatDate(member.valid_until) }}</p>
      </div>
    </div>
  </div>
</template>
