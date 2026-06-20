<script setup lang="ts">
/**
 * Application header with navigation, search bar, and language switcher.
 */
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useSearchStore } from '@/stores/search'

const router = useRouter()
const searchStore = useSearchStore()
const { t, locale } = useI18n()
const searchText = ref('')

const currentLocaleLabel = computed(() => {
  return locale.value === 'zh-CN' ? '中' : 'EN'
})

const otherLocale = computed(() => {
  return locale.value === 'zh-CN' ? 'en' : 'zh-CN'
})

const otherLocaleLabel = computed(() => {
  return locale.value === 'zh-CN' ? 'English' : '中文'
})

function toggleLanguage() {
  locale.value = otherLocale.value
  localStorage.setItem('locale', locale.value)
  // Reload Element Plus locale if needed — but for now,
  // Element Plus will use its default (English).
  // For full Chinese Element Plus, we'd need to import the Chinese locale pack.
}

function handleSearch() {
  searchStore.query = searchText.value
  searchStore.pagination.page = 1
  router.push('/browse')
  searchStore.doSearch()
}
</script>

<template>
  <el-header class="app-header">
    <div class="header-content">
      <div class="logo" @click="router.push('/')">
        <span class="logo-icon">🌳</span>
        <span class="logo-text">{{ t('common.appTitle') }}</span>
      </div>

      <el-menu
        mode="horizontal"
        :default-active="router.currentRoute.value.path"
        class="header-nav"
        @select="(index: string) => router.push(index)"
      >
        <el-menu-item index="/">{{ t('nav.home') }}</el-menu-item>
        <el-menu-item index="/browse">{{ t('nav.browse') }}</el-menu-item>
        <el-menu-item index="/download">{{ t('nav.download') }}</el-menu-item>
      </el-menu>

      <div class="header-actions">
        <div class="header-search">
          <el-input
            v-model="searchText"
            :placeholder="t('nav.searchPlaceholder')"
            clearable
            size="default"
            style="width: 300px"
            @keyup.enter="handleSearch"
          >
            <template #prefix>
              <el-icon><Search /></el-icon>
            </template>
          </el-input>
          <el-button type="primary" @click="handleSearch" style="margin-left: 8px">
            {{ t('nav.searchButton') }}
          </el-button>
        </div>

        <!-- Language Switcher -->
        <el-tooltip
          :content="t('nav.language') + ': ' + otherLocaleLabel"
          placement="bottom"
        >
          <el-button
            class="lang-switcher"
            @click="toggleLanguage"
            text
            size="default"
          >
            <el-icon style="margin-right: 4px"><ChatDotRound /></el-icon>
            {{ currentLocaleLabel }}
          </el-button>
        </el-tooltip>
      </div>
    </div>
  </el-header>
</template>

<style scoped>
.app-header {
  background: #fff;
  border-bottom: 1px solid #e4e7ed;
  padding: 0;
  height: 64px;
  position: sticky;
  top: 0;
  z-index: 100;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.06);
}

.header-content {
  display: flex;
  align-items: center;
  height: 100%;
  max-width: 1400px;
  margin: 0 auto;
  padding: 0 20px;
}

.logo {
  display: flex;
  align-items: center;
  cursor: pointer;
  margin-right: 20px;
  user-select: none;
  flex-shrink: 0;
}

.logo-icon {
  font-size: 28px;
  margin-right: 8px;
}

.logo-text {
  font-size: 17px;
  font-weight: 700;
  color: #2c3e50;
  white-space: nowrap;
}

.header-nav {
  flex: 1;
  border-bottom: none !important;
}

.header-nav .el-menu-item {
  border-bottom: 2px solid transparent;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}

.header-search {
  display: flex;
  align-items: center;
}

.lang-switcher {
  font-weight: 600;
  font-size: 14px;
  color: #2c3e50;
  padding: 4px 10px;
  border-radius: 6px;
  transition: background 0.2s;
}

.lang-switcher:hover {
  background: #f0f2f5;
}
</style>
