/**
 * NcRNA detail store — manages the currently viewed ncRNA and its associated data.
 */
import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getNcRNADetail } from '@/api/search'
import { getExpression, getExpressionHeatmap, getVolcanoData } from '@/api/expression'
import { getFunctionalAnnotation, getNetwork } from '@/api/function'
import type {
  NcRNADetail, ExpressionRecord, ExpressionMatrix,
  VolcanoResponse, FunctionalAnnotation, NetworkResponse,
} from '@/types'

export const useNcRNAStore = defineStore('ncrna', () => {
  const current = ref<NcRNADetail | null>(null)
  const expressions = ref<ExpressionRecord[]>([])
  const heatmap = ref<ExpressionMatrix | null>(null)
  const volcano = ref<VolcanoResponse | null>(null)
  const functional = ref<FunctionalAnnotation | null>(null)
  const network = ref<NetworkResponse | null>(null)
  const loading = ref(false)
  const error = ref<string | null>(null)

  async function fetchDetail(id: number) {
    loading.value = true
    error.value = null
    try {
      current.value = await getNcRNADetail(id)
    } catch (e: any) {
      error.value = e.response?.data?.detail || 'Failed to load ncRNA detail'
    } finally {
      loading.value = false
    }
  }

  async function fetchExpression(id: number, tissue?: string, condition?: string) {
    try {
      expressions.value = await getExpression(id, tissue, condition)
    } catch {
      expressions.value = []
    }
  }

  async function fetchHeatmap(params: {
    ncRNA_ids?: string
    type?: string
    species_id?: number
    tissues?: string
    condition?: string
    max_items?: number
  }) {
    try {
      heatmap.value = await getExpressionHeatmap(params)
    } catch {
      heatmap.value = null
    }
  }

  async function fetchVolcano(id: number, condition: string = 'drought') {
    try {
      volcano.value = await getVolcanoData(id, condition)
    } catch {
      volcano.value = null
    }
  }

  async function fetchFunctional(id: number) {
    try {
      functional.value = await getFunctionalAnnotation(id)
    } catch {
      functional.value = null
    }
  }

  async function fetchNetwork(id: number) {
    try {
      network.value = await getNetwork(id)
    } catch {
      network.value = null
    }
  }

  function clear() {
    current.value = null
    expressions.value = []
    heatmap.value = null
    volcano.value = null
    functional.value = null
    network.value = null
    error.value = null
  }

  return {
    current, expressions, heatmap, volcano, functional, network, loading, error,
    fetchDetail, fetchExpression, fetchHeatmap, fetchVolcano, fetchFunctional, fetchNetwork,
    clear,
  }
})
