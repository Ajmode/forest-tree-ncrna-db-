<script setup lang="ts">
/**
 * Browse page — filterable table of all ncRNAs in the database.
 */
import { onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useSearchStore } from '@/stores/search'
import { useSpeciesStore } from '@/stores/species'
import type { NcRNAListItem, NcRNAType } from '@/types'

const router = useRouter()
const { t } = useI18n()
const searchStore = useSearchStore()
const speciesStore = useSpeciesStore()

const ncRNATypes: NcRNAType[] = ['miRNA', 'lncRNA', 'tRF', 'circRNA']

onMounted(() => {
  speciesStore.fetchSpecies()
  searchStore.doSearch()
})

// Debounced search when filters change
let timer: ReturnType<typeof setTimeout> | null = null
watch(
  () => [searchStore.typeFilter, searchStore.speciesFilter],
  () => {
    searchStore.pagination.page = 1
    if (timer) clearTimeout(timer)
    timer = setTimeout(() => searchStore.doSearch(), 300)
  },
)

function viewDetail(row: NcRNAListItem) {
  router.push(`/ncrna/${row.id}`)
}

function handlePageChange(page: number) {
  searchStore.setPage(page)
}

function handleSizeChange(size: number) {
  searchStore.pagination.size = size
  searchStore.pagination.page = 1
  searchStore.doSearch()
}

const typeColors: Record<string, string> = {
  miRNA: '#3498db',
  lncRNA: '#e74c3c',
  tRF: '#f39c12',
  circRNA: '#2ecc71',
}
</script>

<template>
  <div class="browse-page">
    <h1>{{ t('browse.title') }}</h1>

    <!-- Filters -->
    <div class="filters">
      <el-select
        v-model="searchStore.typeFilter"
        :placeholder="t('browse.filterByType')"
        clearable
        style="width: 160px"
      >
        <el-option
          v-for="rtype in ncRNATypes"
          :key="rtype"
          :label="t(`rnaTypes.${rtype}`)"
          :value="rtype"
        />
      </el-select>

      <el-select
        v-model="searchStore.speciesFilter"
        :placeholder="t('browse.filterBySpecies')"
        clearable
        style="width: 220px"
      >
        <el-option
          v-for="sp in speciesStore.species"
          :key="sp.id"
          :label="sp.common_name || sp.name"
          :value="sp.id"
        />
      </el-select>

      <el-button @click="searchStore.resetFilters()" text type="primary">
        {{ t('browse.clearFilters') }}
      </el-button>

      <span class="result-count">
        {{ t('browse.resultsFound', { count: searchStore.pagination.total }) }}
      </span>
    </div>

    <!-- Table -->
    <el-table
      :data="searchStore.results"
      v-loading="searchStore.loading"
      stripe
      style="width: 100%"
      @row-click="viewDetail"
      highlight-current-row
      :empty-text="t('browse.noResults')"
    >
      <el-table-column prop="id" :label="t('browse.columns.id')" width="70" sortable />
      <el-table-column :label="t('browse.columns.name')" prop="name" min-width="180" sortable>
        <template #default="{ row }">
          <el-link type="primary" @click.stop="viewDetail(row)">
            {{ row.name }}
          </el-link>
        </template>
      </el-table-column>
      <el-table-column :label="t('browse.columns.type')" prop="type" width="100">
        <template #default="{ row }">
          <el-tag
            :color="typeColors[row.type]"
            effect="dark"
            size="small"
            style="color: white; border: none"
          >
            {{ t(`rnaTypes.${row.type}`) }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column :label="t('browse.columns.family')" prop="family" width="110">
        <template #default="{ row }">
          <el-tag v-if="row.family" size="small" type="info" effect="plain">
            {{ row.family }}
          </el-tag>
          <span v-else style="color: #ccc">—</span>
        </template>
      </el-table-column>
      <el-table-column :label="t('browse.columns.species')" prop="species_name" min-width="180" sortable />
      <el-table-column :label="t('browse.columns.length')" prop="length" width="120" sortable />
      <el-table-column :label="t('browse.columns.annotation')" prop="annotation" min-width="300" show-overflow-tooltip />
    </el-table>

    <!-- Pagination -->
    <div class="pagination-wrapper" v-if="searchStore.pagination.total > 0">
      <el-pagination
        v-model:current-page="searchStore.pagination.page"
        v-model:page-size="searchStore.pagination.size"
        :page-sizes="[10, 20, 50, 100]"
        :total="searchStore.pagination.total"
        layout="total, sizes, prev, pager, next, jumper"
        @current-change="handlePageChange"
        @size-change="handleSizeChange"
      />
    </div>
  </div>
</template>

<style scoped>
.browse-page h1 {
  font-size: 24px;
  margin-bottom: 20px;
}

.filters {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 16px;
  flex-wrap: wrap;
}

.result-count {
  font-size: 13px;
  color: #7f8c8d;
  margin-left: auto;
}

.pagination-wrapper {
  display: flex;
  justify-content: center;
  margin-top: 20px;
}
</style>
