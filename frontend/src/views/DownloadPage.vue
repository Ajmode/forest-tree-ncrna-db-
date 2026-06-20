<script setup lang="ts">
/**
 * Download page — bulk export of ncRNA sequences and expression data.
 */
import { onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { useSpeciesStore } from '@/stores/species'
import { downloadNcRNAs, downloadExpression } from '@/api/download'
import type { NcRNAType } from '@/types'

const { t } = useI18n()
const speciesStore = useSpeciesStore()

const ncRNATypes: NcRNAType[] = ['miRNA', 'lncRNA', 'tRF', 'circRNA']

// ncRNA download form
const ncType = ref('')
const ncSpeciesId = ref<number | null>(null)
const ncFormat = ref<'csv' | 'fasta'>('csv')

// Expression download form
const exprNcRNAIds = ref('')
const exprTissue = ref('')
const exprCondition = ref('')

onMounted(() => {
  speciesStore.fetchSpecies()
})

function handleDownloadNcRNA() {
  downloadNcRNAs({
    type: ncType.value || undefined,
    species_id: ncSpeciesId.value || undefined,
    format: ncFormat.value,
  })
}

function handleDownloadExpression() {
  downloadExpression({
    ncRNA_ids: exprNcRNAIds.value || undefined,
    tissue: exprTissue.value || undefined,
    condition: exprCondition.value || undefined,
  })
}
</script>

<template>
  <div class="download-page">
    <h1>{{ t('download.title') }}</h1>
    <p class="intro">
      {{ t('download.intro') }}
    </p>

    <!-- ncRNA Download -->
    <el-card class="download-card">
      <template #header>
        <h3>{{ t('download.ncrnaTitle') }}</h3>
      </template>
      <el-form label-width="150px">
        <el-form-item :label="t('download.ncrnaType')">
          <el-select v-model="ncType" :placeholder="t('download.ncrnaTypeAll')" clearable style="width: 200px">
            <el-option v-for="rtype in ncRNATypes" :key="rtype" :label="t(`rnaTypes.${rtype}`)" :value="rtype" />
          </el-select>
        </el-form-item>
        <el-form-item :label="t('download.species')">
          <el-select v-model="ncSpeciesId" :placeholder="t('download.speciesAll')" clearable style="width: 320px">
            <el-option
              v-for="sp in speciesStore.species"
              :key="sp.id"
              :label="`${sp.common_name || sp.name} (${sp.name})`"
              :value="sp.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item :label="t('download.format')">
          <el-radio-group v-model="ncFormat">
            <el-radio value="csv">{{ t('download.formatCSV') }}</el-radio>
            <el-radio value="fasta">{{ t('download.formatFASTA') }}</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleDownloadNcRNA">
            {{ t('download.downloadNcRNA') }}
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- Expression Download -->
    <el-card class="download-card">
      <template #header>
        <h3>{{ t('download.expressionTitle') }}</h3>
      </template>
      <el-form label-width="150px">
        <el-form-item :label="t('download.ncrnaIds')">
          <el-input
            v-model="exprNcRNAIds"
            :placeholder="t('download.ncrnaIdsPlaceholder')"
            style="width: 420px"
          />
        </el-form-item>
        <el-form-item :label="t('download.tissueFilter')">
          <el-input
            v-model="exprTissue"
            :placeholder="t('download.tissuePlaceholder')"
            style="width: 300px"
          />
        </el-form-item>
        <el-form-item :label="t('download.conditionFilter')">
          <el-input
            v-model="exprCondition"
            :placeholder="t('download.conditionPlaceholder')"
            style="width: 300px"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleDownloadExpression">
            {{ t('download.downloadExpression') }}
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- API Info -->
    <el-card class="download-card">
      <template #header>
        <h3>{{ t('download.apiTitle') }}</h3>
      </template>
      <p>{{ t('download.apiDescription') }}</p>
      <p style="margin-top: 8px">
        {{ t('download.apiDescription') }}
        <el-link href="/docs" target="_blank" type="primary">{{ t('download.apiDocs') }}</el-link>
      </p>
      <p style="margin-top: 8px; font-size: 13px; color: #7f8c8d;">
        {{ t('download.apiInfo') }}
      </p>
    </el-card>
  </div>
</template>

<style scoped>
.download-page {
  max-width: 800px;
  margin: 0 auto;
}

.download-page h1 {
  font-size: 24px;
  margin-bottom: 8px;
}

.intro {
  color: #555;
  margin-bottom: 24px;
}

.download-card {
  margin-bottom: 20px;
}

.download-card h3 {
  margin: 0;
  font-size: 16px;
}
</style>
