/**
 * Expression data API calls.
 */
import client from './client'
import type { ExpressionRecord, ExpressionMatrix, VolcanoResponse } from '@/types'

export async function getExpression(
  ncRNAId: number,
  tissue?: string,
  condition?: string,
): Promise<ExpressionRecord[]> {
  const { data } = await client.get(`/ncrna/${ncRNAId}/expression`, {
    params: { tissue, condition },
  })
  return data
}

export async function getExpressionHeatmap(params: {
  ncRNA_ids?: string
  type?: string
  species_id?: number
  tissues?: string
  condition?: string
  max_items?: number
}): Promise<ExpressionMatrix> {
  const { data } = await client.get('/expression/heatmap', { params })
  return data
}

export async function getVolcanoData(
  ncRNAId: number,
  condition: string = 'drought',
): Promise<VolcanoResponse> {
  const { data } = await client.get(`/expression/volcano/${ncRNAId}`, {
    params: { condition },
  })
  return data
}
