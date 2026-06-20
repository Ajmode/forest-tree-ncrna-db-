<script setup lang="ts">
/**
 * ncRNA Detail page — tabs for overview, expression, function, and structure.
 */
import { onMounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useNcRNAStore } from '@/stores/ncrna'
import ExpressionHeatmap from '@/components/charts/ExpressionHeatmap.vue'
import VolcanoPlot from '@/components/charts/VolcanoPlot.vue'
import CoexpressionNetwork from '@/components/charts/CoexpressionNetwork.vue'
import SecondaryStructure from '@/components/charts/SecondaryStructure.vue'

const route = useRoute()
const { t } = useI18n()
const store = useNcRNAStore()
const activeTab = ref('overview')

const props = defineProps<{ id?: string }>()

onMounted(() => {
  loadData()
})

watch(() => route.params.id, () => {
  loadData()
})

async function loadData() {
  const ncRNAId = Number(props.id || route.params.id)
  if (!ncRNAId) return

  await store.fetchDetail(ncRNAId)
  if (store.current) {
    store.fetchExpression(ncRNAId)
    store.fetchFunctional(ncRNAId)
    store.fetchNetwork(ncRNAId)
    store.fetchVolcano(ncRNAId)
    store.fetchHeatmap({
      ncRNA_ids: String(ncRNAId),
      type: store.current.type,
      species_id: store.current.species_id,
      max_items: 30,
    })
  }
}

function copySequence() {
  if (store.current?.sequence) {
    navigator.clipboard?.writeText(store.current.sequence)
  }
}

function downloadFasta() {
  if (!store.current) return
  const fasta = `>${store.current.name}|${store.current.type}|${store.current.species_name}\n${store.current.sequence}`
  const blob = new Blob([fasta], { type: 'text/plain' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `${store.current.name}.fasta`
  a.click()
  URL.revokeObjectURL(url)
}

const typeColors: Record<string, string> = {
  miRNA: '#3498db', lncRNA: '#e74c3c', tRF: '#f39c12', circRNA: '#2ecc71',
}
</script>

<template>
  <div class="detail-page" v-loading="store.loading">
    <div v-if="store.error" class="error-box">
      <el-result icon="error" :title="store.error" />
    </div>

    <template v-if="store.current">
      <!-- Header -->
      <div class="detail-header">
        <div class="detail-title">
          <h1>{{ store.current.name }}</h1>
          <el-tag
            :color="typeColors[store.current.type]"
            effect="dark"
            size="large"
            style="color: white; border: none"
          >
            {{ t(`rnaTypes.${store.current.type}`) }}
          </el-tag>
          <el-tag
            v-if="store.current.family"
            type="info"
            size="large"
            effect="plain"
          >
            {{ store.current.family }}
          </el-tag>
        </div>
        <p class="detail-subtitle">
          <strong>{{ t('detail.species') }}:</strong> {{ store.current.species_name }}
          <template v-if="store.current.species_common_name">
            ({{ store.current.species_common_name }})
          </template>
          &nbsp;|&nbsp;
          <strong>{{ t('detail.length') }}:</strong> {{ store.current.length }} nt
          <template v-if="store.current.genomic_location">
            &nbsp;|&nbsp;
            <strong>{{ t('detail.location') }}:</strong> {{ store.current.genomic_location }}
          </template>
        </p>
      </div>

      <!-- Tabs -->
      <el-tabs v-model="activeTab" type="border-card">
        <!-- Overview Tab -->
        <el-tab-pane :label="t('detail.tabs.overview')" name="overview">
          <div class="tab-content">
            <el-descriptions :column="2" border>
              <el-descriptions-item :label="t('detail.overview.name')">{{ store.current.name }}</el-descriptions-item>
              <el-descriptions-item :label="t('detail.overview.type')">{{ t(`rnaTypes.${store.current.type}`) }}</el-descriptions-item>
              <el-descriptions-item v-if="store.current.family" :label="t('detail.overview.family')">
                <el-tag size="small" type="info">{{ store.current.family }}</el-tag>
              </el-descriptions-item>
              <el-descriptions-item :label="t('detail.overview.species')">{{ store.current.species_name }}</el-descriptions-item>
              <el-descriptions-item :label="t('detail.overview.length')">{{ store.current.length }} nt</el-descriptions-item>
              <el-descriptions-item :label="t('detail.overview.genomicLocation')" :span="2">
                {{ store.current.genomic_location || 'N/A' }}
              </el-descriptions-item>
              <el-descriptions-item :label="t('detail.overview.annotation')" :span="2">
                {{ store.current.annotation || t('detail.function.noAnnotation') }}
              </el-descriptions-item>
            </el-descriptions>

            <!-- Expression Summary -->
            <div class="section" v-if="store.current.expression_summary">
              <h3>{{ t('detail.overview.expressionSummary') }}</h3>
              <el-row :gutter="16">
                <el-col :span="6">
                  <el-statistic :title="t('detail.overview.totalEntries')" :value="store.current.expression_summary.total_entries" />
                </el-col>
                <el-col :span="6">
                  <el-statistic :title="t('detail.overview.tissues')" :value="store.current.expression_summary.tissue_count" />
                </el-col>
                <el-col :span="6">
                  <el-statistic :title="t('detail.overview.conditions')" :value="store.current.expression_summary.condition_count" />
                </el-col>
                <el-col :span="6">
                  <el-statistic
                    :title="t('detail.overview.avgExpression')"
                    :value="store.current.expression_summary.avg_expression"
                    :precision="2"
                  />
                </el-col>
              </el-row>
            </div>

            <!-- Functional Summary -->
            <div class="section" v-if="store.functional">
              <h3>{{ t('detail.overview.functionalAnnotation') }}</h3>
              <p v-if="store.functional.predicted_function">
                <strong>{{ t('detail.overview.predictedFunction') }}:</strong> {{ store.functional.predicted_function }}
              </p>
              <p v-if="store.functional.subcellular_localization">
                <strong>{{ t('detail.overview.subcellularLocalization') }}:</strong> {{ store.functional.subcellular_localization }}
              </p>
            </div>
          </div>
        </el-tab-pane>

        <!-- Expression Tab -->
        <el-tab-pane :label="t('detail.tabs.expression')" name="expression">
          <div class="tab-content">
            <!-- Heatmap -->
            <div class="section" v-if="store.heatmap && store.heatmap.tissues.length > 0">
              <h3>{{ t('detail.expression.heatmapTitle') }}</h3>
              <ExpressionHeatmap :matrix="store.heatmap" />
            </div>
            <div v-else class="no-data">
              <el-empty :description="t('detail.expression.noHeatmap')" />
            </div>

            <!-- Volcano Plot -->
            <div class="section" v-if="store.volcano && store.volcano.data.length > 0">
              <h3>{{ t('detail.expression.volcanoTitle') }}</h3>
              <VolcanoPlot :data="store.volcano" />
            </div>

            <!-- Expression Table -->
            <div class="section" v-if="store.expressions.length > 0">
              <h3>{{ t('detail.expression.recordsTitle') }}</h3>
              <el-table :data="store.expressions" stripe max-height="400">
                <el-table-column :label="t('detail.expression.columnTissue')" prop="tissue" width="120" />
                <el-table-column :label="t('detail.expression.columnStage')" prop="developmental_stage" width="120" />
                <el-table-column :label="t('detail.expression.columnCondition')" prop="condition" width="130" />
                <el-table-column :label="t('detail.expression.columnValue')" prop="expression_value" width="100" sortable />
                <el-table-column :label="t('detail.expression.columnUnit')" prop="expression_unit" width="80" />
                <el-table-column :label="t('detail.expression.columnLog2FC')" prop="log2_fold_change" width="90">
                  <template #default="{ row }">
                    <span v-if="row.log2_fold_change" :style="{ color: row.log2_fold_change > 0 ? '#e74c3c' : '#3498db' }">
                      {{ row.log2_fold_change }}
                    </span>
                    <span v-else>—</span>
                  </template>
                </el-table-column>
                <el-table-column :label="t('detail.expression.columnPValue')" prop="p_value" width="100" />
                <el-table-column :label="t('detail.expression.columnExperiment')" prop="experiment_accession" min-width="140" />
              </el-table>
            </div>
          </div>
        </el-tab-pane>

        <!-- Function Tab -->
        <el-tab-pane :label="t('detail.tabs.function')" name="function">
          <div class="tab-content">
            <!-- GO Terms -->
            <div class="section" v-if="store.functional?.go_terms?.length">
              <h3>{{ t('detail.function.goTerms') }}</h3>
              <div class="go-list">
                <el-tag
                  v-for="go in store.functional.go_terms"
                  :key="go.id"
                  type="info"
                  effect="plain"
                  style="margin: 4px"
                >
                  {{ go.id }}: {{ go.term }}
                  <el-tooltip :content="`${t('detail.function.evidence')}: ${go.evidence}`" placement="top">
                    <span style="color: #909399; margin-left: 4px">ⓘ</span>
                  </el-tooltip>
                </el-tag>
              </div>
            </div>

            <!-- KEGG Pathways -->
            <div class="section" v-if="store.functional?.kegg_pathways?.length">
              <h3>{{ t('detail.function.keggPathways') }}</h3>
              <el-table :data="store.functional.kegg_pathways" stripe>
                <el-table-column :label="t('detail.function.pathwayId')" prop="id" width="160" />
                <el-table-column :label="t('detail.function.pathwayName')" prop="name" min-width="200" />
                <el-table-column :label="t('detail.function.description')" prop="description" min-width="300" />
              </el-table>
            </div>

            <!-- Target Genes -->
            <div class="section" v-if="store.functional?.target_genes?.length">
              <h3>{{ t('detail.function.targetGenes') }}</h3>
              <el-table :data="store.functional.target_genes" stripe>
                <el-table-column :label="t('detail.function.geneId')" prop="gene_id" min-width="180" />
                <el-table-column :label="t('detail.function.geneName')" prop="gene_name" min-width="150" />
                <el-table-column :label="t('detail.function.predictionScore')" prop="score" width="150" sortable>
                  <template #default="{ row }">
                    <el-progress :percentage="Math.round(row.score * 100)" :color="row.score > 0.8 ? '#67c23a' : '#e6a23c'" />
                  </template>
                </el-table-column>
              </el-table>
            </div>

            <!-- Co-expression Network -->
            <div class="section" v-if="store.network && store.network.nodes.length > 1">
              <h3>{{ t('detail.function.networkTitle') }}</h3>
              <CoexpressionNetwork :network="store.network" />
            </div>
            <div v-else class="no-data">
              <el-empty :description="t('detail.function.noNetwork')" />
            </div>
          </div>
        </el-tab-pane>

        <!-- Structure Tab -->
        <el-tab-pane :label="t('detail.tabs.structure')" name="structure">
          <div class="tab-content">
            <!-- Sequence -->
            <div class="section">
              <h3>{{ t('detail.structure.sequenceTitle') }}</h3>
              <div class="sequence-display">
                <code>{{ store.current.sequence }}</code>
              </div>
              <div style="margin-top: 8px">
                <el-button size="small" @click="copySequence">
                  {{ t('detail.structure.copySequence') }}
                </el-button>
              </div>
            </div>

            <!-- Secondary Structure -->
            <div class="section" v-if="store.current.secondary_structure">
              <h3>{{ t('detail.structure.structureTitle') }}</h3>
              <SecondaryStructure
                :sequence="store.current.sequence"
                :dot-bracket="store.current.secondary_structure"
              />
            </div>
            <div v-else class="no-data">
              <el-empty :description="t('detail.structure.noStructure')" />
            </div>

            <!-- FASTA Download -->
            <div class="section">
              <h3>{{ t('detail.structure.exportTitle') }}</h3>
              <el-button type="primary" @click="downloadFasta">
                {{ t('detail.structure.downloadFasta') }}
              </el-button>
            </div>
          </div>
        </el-tab-pane>
      </el-tabs>
    </template>
  </div>
</template>

<style scoped>
.detail-page {
  max-width: 1200px;
  margin: 0 auto;
}

.detail-header {
  margin-bottom: 20px;
}

.detail-title {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 8px;
}

.detail-title h1 {
  font-size: 28px;
  margin: 0;
}

.detail-subtitle {
  font-size: 14px;
  color: #555;
}

.tab-content {
  padding: 10px 0;
}

.section {
  margin-top: 24px;
}

.section h3 {
  font-size: 17px;
  margin-bottom: 12px;
  color: #2c3e50;
  border-bottom: 1px solid #ebeef5;
  padding-bottom: 8px;
}

.sequence-display {
  background: #f8f9fa;
  border: 1px solid #dee2e6;
  border-radius: 6px;
  padding: 16px;
  max-height: 200px;
  overflow-y: auto;
}

.sequence-display code {
  font-family: 'Courier New', monospace;
  font-size: 14px;
  word-break: break-all;
  line-height: 1.6;
  color: #2c3e50;
}

.go-list {
  display: flex;
  flex-wrap: wrap;
}

.no-data {
  padding: 20px 0;
}

.error-box {
  padding: 40px;
}
</style>
