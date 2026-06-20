/**
 * vue-i18n configuration for the Forest Tree ncRNA Database.
 * Supports English (en) and Simplified Chinese (zh-CN).
 */
import { createI18n } from 'vue-i18n'
import en from '@/locales/en'
import zhCN from '@/locales/zh-CN'

// Detect saved language or browser preference
function getInitialLocale(): string {
  const saved = localStorage.getItem('locale')
  if (saved && (saved === 'en' || saved === 'zh-CN')) {
    return saved
  }
  // Fall back to browser language
  const browser = navigator.language
  if (browser.startsWith('zh')) return 'zh-CN'
  return 'en'
}

const i18n = createI18n({
  legacy: false,           // Use Composition API mode
  locale: getInitialLocale(),
  fallbackLocale: 'en',
  globalInjection: true,   // Inject $t() globally
  messages: {
    en,
    'zh-CN': zhCN,
  },
})

export default i18n
