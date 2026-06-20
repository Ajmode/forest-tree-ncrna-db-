/**
 * Species store — manages the list of forest tree species.
 */
import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getSpecies } from '@/api/search'
import type { Species } from '@/types'

export const useSpeciesStore = defineStore('species', () => {
  const species = ref<Species[]>([])
  const loading = ref(false)
  const selectedId = ref<number | null>(null)

  async function fetchSpecies() {
    if (species.value.length > 0) return
    loading.value = true
    try {
      species.value = await getSpecies()
    } finally {
      loading.value = false
    }
  }

  function setSelected(id: number | null) {
    selectedId.value = id
  }

  return { species, loading, selectedId, fetchSpecies, setSelected }
})
