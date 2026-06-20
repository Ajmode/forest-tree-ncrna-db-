/**
 * Functional annotation and network API calls.
 */
import client from './client'
import type { FunctionalAnnotation, NetworkResponse } from '@/types'

export async function getFunctionalAnnotation(ncRNAId: number): Promise<FunctionalAnnotation> {
  const { data } = await client.get(`/ncrna/${ncRNAId}/function`)
  return data
}

export async function getNetwork(ncRNAId: number): Promise<NetworkResponse> {
  const { data } = await client.get(`/ncrna/${ncRNAId}/network`)
  return data
}
