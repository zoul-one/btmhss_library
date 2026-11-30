<script setup>
defineProps({
  // 'hero' = full width with rounded corners; 'sidebar' = compact, fits the 15rem sidebar
  variant: { type: String, default: 'hero' },
})
const base = '/assets/btmhss_library/images/vangmayam_banner'
</script>

<template>
  <picture class="block">
    <source :srcset="`${base}.webp`" type="image/webp" />
    <img
      :src="`${base}.jpg`"
      alt="വാങ്മയം — Bafakhy Thangal Memorial HSS Thurayur"
      width="1089"
      height="240"
      class="block h-auto w-full select-none"
      :class="variant === 'sidebar' ? 'rounded-4 shadow-sm' : 'rounded-7 shadow-md'"
      draggable="false"
    />
  </picture>
</template>
