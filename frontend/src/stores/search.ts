/**
 * Search store — manages search state, results, and pagination.
 */
import { defineStore } from 'pinia'
import { ref, reactive } from 'vue'
import { searchNcRNAs, getStats } from '@/api/search'
import type { NcRNAListItem, SearchParams, StatsResponse } from '@/types'

export const useSearchStore = defineStore('search', () => {
  const query = ref('')
  const typeFilter = ref<string>('')
  const speciesFilter = ref<number | null>(null)
  const tissueFilter = ref('')
  const results = ref<NcRNAListItem[]>([])
  const loading = ref(false)
  const stats = ref<StatsResponse | null>(null)

  const pagination = reactive({
    page: 1,
    size: 20,
    total: 0,
    pages: 0,
  })

  async function doSearch() {
    loading.value = true
    try {
      const params: SearchParams = {
        page: pagination.page,
        size: pagination.size,
      }
      if (query.value) params.q = query.value
      if (typeFilter.value) params.type = typeFilter.value as SearchParams['type']
      if (speciesFilter.value) params.species_id = speciesFilter.value
      if (tissueFilter.value) params.tissue = tissueFilter.value

      const response = await searchNcRNAs(params)
      results.value = response.items
      pagination.total = response.total
      pagination.pages = response.pages
    } finally {
      loading.value = false
    }
  }

  async function fetchStats() {
    try {
      stats.value = await getStats()
    } catch {
      // Stats are optional; fail silently
    }
  }

  function setPage(page: number) {
    pagination.page = page
    doSearch()
  }

  function resetFilters() {
    query.value = ''
    typeFilter.value = ''
    speciesFilter.value = null
    tissueFilter.value = ''
    pagination.page = 1
    doSearch()
  }

  return {
    query, typeFilter, speciesFilter, tissueFilter,
    results, loading, stats, pagination,
    doSearch, fetchStats, setPage, resetFilters,
  }
})
