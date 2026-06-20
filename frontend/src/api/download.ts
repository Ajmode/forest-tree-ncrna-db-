/**
 * Download API — triggers file downloads in the browser.
 */
import client from './client'

export function downloadNcRNAs(params: {
  type?: string
  species_id?: number
  format?: 'csv' | 'fasta'
}): void {
  const url = client.defaults.baseURL + '/download/ncrna'
  const query = new URLSearchParams()
  if (params.type) query.set('type', params.type)
  if (params.species_id) query.set('species_id', String(params.species_id))
  if (params.format) query.set('format', params.format)

  // Trigger browser download
  window.open(`${url}?${query.toString()}`, '_blank')
}

export function downloadExpression(params: {
  ncRNA_ids?: string
  tissue?: string
  condition?: string
}): void {
  const url = client.defaults.baseURL + '/download/expression'
  const query = new URLSearchParams()
  if (params.ncRNA_ids) query.set('ncRNA_ids', params.ncRNA_ids)
  if (params.tissue) query.set('tissue', params.tissue)
  if (params.condition) query.set('condition', params.condition)

  window.open(`${url}?${query.toString()}`, '_blank')
}
