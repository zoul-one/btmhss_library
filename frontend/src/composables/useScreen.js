import { useMediaQuery } from '@vueuse/core'

/** One breakpoint for the whole app: sidebar layout from 768px, bottom tabs below. */
const isDesktop = useMediaQuery('(min-width: 768px)')
export const useScreen = () => ({ isDesktop })
