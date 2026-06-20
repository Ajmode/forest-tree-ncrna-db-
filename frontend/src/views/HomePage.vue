<script setup lang="ts">
/**
 * Home page — overview with stats cards, search bar, and quick links.
 */
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useSearchStore } from '@/stores/search'
import { useSpeciesStore } from '@/stores/species'
import { getStats } from '@/api/search'

const router = useRouter()
const { t } = useI18n()
const searchStore = useSearchStore()
const speciesStore = useSpeciesStore()
const searchText = ref('')

const stats = ref<any>(null)

onMounted(async () => {
  try {
    stats.value = await getStats()
  } catch { /* ignore */ }
  speciesStore.fetchSpecies()
})

function doSearch() {
  searchStore.query = searchText.value
  searchStore.pagination.page = 1
  router.push('/browse')
  searchStore.doSearch()
}

function browseByType(type: string) {
  searchStore.typeFilter = type
  searchStore.pagination.page = 1
  router.push('/browse')
  searchStore.doSearch()
}

const typeColors: Record<string, string> = {
  miRNA: '#3498db',
  lncRNA: '#e74c3c',
  tRF: '#f39c12',
  circRNA: '#2ecc71',
}

const typeInfo = [
  { type: 'miRNA', icon: '🧬', color: '#3498db' },
  { type: 'lncRNA', icon: '📜', color: '#e74c3c' },
  { type: 'tRF', icon: '🔬', color: '#f39c12' },
  { type: 'circRNA', icon: '⭕', color: '#2ecc71' },
]
</script>

<template>
  <div class="home-page">
    <!-- Hero section -->
    <section class="hero">
      <h1>{{ t('home.heroTitle') }}</h1>
      <p class="hero-subtitle">
        {{ t('home.heroSubtitle') }}
      </p>

      <div class="hero-search">
        <el-input
          v-model="searchText"
          :placeholder="t('home.searchPlaceholder')"
          size="large"
          clearable
          @keyup.enter="doSearch"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
        <el-button type="primary" size="large" @click="doSearch" style="margin-left: 12px">
          {{ t('home.searchButton') }}
        </el-button>
      </div>
    </section>

    <!-- Stats cards -->
    <section class="stats-section" v-if="stats">
      <h2>{{ t('home.overviewTitle') }}</h2>
      <div class="stats-grid">
        <el-card class="stat-card">
          <div class="stat-value">{{ stats.total_ncrnas }}</div>
          <div class="stat-label">{{ t('home.totalNcRNAs') }}</div>
        </el-card>
        <el-card class="stat-card">
          <div class="stat-value">{{ stats.total_species }}</div>
          <div class="stat-label">{{ t('home.totalSpecies') }}</div>
        </el-card>
        <el-card class="stat-card">
          <div class="stat-value">{{ stats.total_experiments }}</div>
          <div class="stat-label">{{ t('home.totalExperiments') }}</div>
        </el-card>
        <el-card
          v-for="(count, type) in stats.by_type"
          :key="type"
          class="stat-card stat-card-clickable"
          @click="browseByType(String(type))"
        >
          <div class="stat-value" :style="{ color: typeColors[type] || '#666' }">
            {{ count }}
          </div>
          <div class="stat-label">{{ t(`rnaTypes.${type}`) }}</div>
        </el-card>
      </div>
    </section>

    <!-- Browse by type -->
    <section class="browse-section">
      <h2>{{ t('home.browseByType') }}</h2>
      <div class="type-cards">
        <el-card
          v-for="info in typeInfo"
          :key="info.type"
          class="type-card"
          shadow="hover"
          @click="browseByType(info.type)"
        >
          <div class="type-card-header">
            <span class="type-icon">{{ info.icon }}</span>
            <span class="type-name" :style="{ color: info.color }">{{ t(`rnaTypes.${info.type}`) }}</span>
          </div>
          <p class="type-desc">{{ t(`home.typeDescriptions.${info.type}`) }}</p>
        </el-card>
      </div>
    </section>

    <!-- Species list -->
    <section class="species-section">
      <h2>{{ t('home.speciesTitle') }}</h2>
      <div class="species-grid">
        <el-card
          v-for="sp in speciesStore.species"
          :key="sp.id"
          class="species-card"
          shadow="hover"
        >
          <h3>{{ sp.common_name || sp.name }}</h3>
          <p class="species-scientific">{{ sp.name }}</p>
          <el-tag size="small">{{ t('home.ncRNAsCount', { count: sp.ncrna_count }) }}</el-tag>
        </el-card>
      </div>
    </section>
  </div>
</template>

<style scoped>
.home-page {
  max-width: 1200px;
  margin: 0 auto;
}

/* Hero */
.hero {
  text-align: center;
  padding: 50px 20px 40px;
  background: linear-gradient(135deg, #1a5276 0%, #2e86c1 50%, #3498db 100%);
  border-radius: 12px;
  color: white;
  margin-bottom: 40px;
}

.hero h1 {
  font-size: 36px;
  font-weight: 700;
  margin-bottom: 12px;
}

.hero-subtitle {
  font-size: 16px;
  max-width: 700px;
  margin: 0 auto 30px;
  line-height: 1.6;
  opacity: 0.9;
}

.hero-search {
  display: flex;
  justify-content: center;
  max-width: 650px;
  margin: 0 auto;
}

/* Stats */
.stats-section h2, .browse-section h2, .species-section h2 {
  font-size: 22px;
  margin-bottom: 16px;
  color: #2c3e50;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 16px;
  margin-bottom: 40px;
}

.stat-card {
  text-align: center;
  padding: 10px;
}

.stat-card-clickable {
  cursor: pointer;
  transition: transform 0.2s;
}

.stat-card-clickable:hover {
  transform: translateY(-2px);
}

.stat-value {
  font-size: 32px;
  font-weight: 700;
  color: #2c3e50;
}

.stat-label {
  font-size: 14px;
  color: #7f8c8d;
  margin-top: 4px;
}

/* Type cards */
.type-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 16px;
  margin-bottom: 40px;
}

.type-card {
  cursor: pointer;
  transition: transform 0.2s;
}

.type-card:hover {
  transform: translateY(-3px);
}

.type-card-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 10px;
}

.type-icon {
  font-size: 28px;
}

.type-name {
  font-size: 20px;
  font-weight: 600;
}

.type-desc {
  font-size: 13px;
  line-height: 1.6;
  color: #555;
}

/* Species */
.species-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 16px;
  margin-bottom: 40px;
}

.species-card h3 {
  font-size: 16px;
  margin-bottom: 4px;
}

.species-scientific {
  font-style: italic;
  font-size: 13px;
  color: #7f8c8d;
  margin-bottom: 8px;
}
</style>
