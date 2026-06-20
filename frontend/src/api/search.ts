/**
 * Search and ncRNA detail API calls.
 */
import client from './client'
import type { PaginationResponse, NcRNAListItem, NcRNADetail, SearchParams } from '@/types'

export async function searchNcRNAs(params: SearchParams): Promise<PaginationResponse<NcRNAListItem>> {
  const { data } = await client.get('/search', { params })
  return data
}

export async function getNcRNADetail(id: number): Promise<NcRNADetail> {
  const { data } = await client.get(`/ncrna/${id}`)
  return data
}

export async function getTissues(): Promise<string[]> {
  const { data } = await client.get('/tissues')
  return data
}

export async function getConditions(): Promise<string[]> {
  const { data } = await client.get('/conditions')
  return data
}

export async function getStats() {
  const { data } = await client.get('/stats')
  return data
}

export async function getSpecies() {
  const { data } = await client.get('/species')
  return data
}
