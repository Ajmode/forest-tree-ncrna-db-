<script setup lang="ts">
/**
 * Volcano plot for differential expression visualization using ECharts.
 * X-axis: log2 fold change, Y-axis: -log10 p-value.
 * Significant points highlighted in red (up) and blue (down).
 */
import { onMounted, onUnmounted, ref, watch, computed } from 'vue'
import { useI18n } from 'vue-i18n'
import * as echarts from 'echarts/core'
import { ScatterChart } from 'echarts/charts'
import {
  TooltipComponent,
  GridComponent,
  ToolboxComponent,
  LegendComponent,
} from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'
import type { VolcanoResponse } from '@/types'

echarts.use([
  ScatterChart,
  TooltipComponent,
  GridComponent,
  ToolboxComponent,
  LegendComponent,
  CanvasRenderer,
])

const { t, locale } = useI18n()

const props = defineProps<{
  data: VolcanoResponse
}>()

const chartRef = ref<HTMLDivElement>()
let chartInstance: echarts.ECharts | null = null

const hasData = computed(() => props.data?.data?.length > 0)

function buildOption() {
  const points = props.data.data

  // Separate significant and non-significant
  const upRegulated = points.filter(p => p.significant && p.log2_fold_change > 0)
  const downRegulated = points.filter(p => p.significant && p.log2_fold_change < 0)
  const notSignificant = points.filter(p => !p.significant)

  const upLabel = t('charts.volcano.upregulated')
  const downLabel = t('charts.volcano.downregulated')
  const nsLabel = t('charts.volcano.notSignificant')

  const makeSeries = (name: string, color: string, data: typeof points) => ({
    name,
    type: 'scatter' as const,
    data: data.map(p => [p.log2_fold_change, p.neg_log10_pvalue, p.ncRNA_name]),
    symbolSize: 8,
    itemStyle: { color },
    emphasis: {
      focus: 'series' as const,
      label: {
        show: true,
        formatter: (params: any) => params.data[2],
        position: 'top' as const,
      },
    },
  })

  const allX = points.map(p => Math.abs(p.log2_fold_change))
  const maxX = Math.max(...allX, 3) + 0.5
  const maxY = Math.max(...points.map(p => p.neg_log10_pvalue), 5) + 1
  const p05Threshold = -Math.log10(0.05)

  return {
    tooltip: {
      trigger: 'item',
      formatter: (params: any) => {
        const d = params.data
        if (!d || d.length < 3) return ''
        const sigLabel = d[0] !== undefined && Math.abs(d[0]) >= 1 && d[1] >= p05Threshold
          ? `<span style="color:#e74c3c;font-weight:bold">● ${t('charts.volcano.significant')}</span><br/>`
          : `<span style="color:#bdc3c7">○ ${t('charts.volcano.notSignificantLabel')}</span><br/>`
        return `<strong>${d[2]}</strong><br/>
                ${t('charts.volcano.log2FC')}: <strong>${Number(d[0]).toFixed(3)}</strong><br/>
                ${t('charts.volcano.negLog10P')}: <strong>${Number(d[1]).toFixed(3)}</strong><br/>
                ${sigLabel}`
      },
    },
    grid: {
      left: '12%',
      right: '6%',
      bottom: '12%',
      top: '8%',
    },
    xAxis: {
      name: t('charts.volcano.log2FC'),
      nameLocation: 'center' as const,
      nameGap: 30,
      nameTextStyle: { fontSize: 13 },
      min: -maxX,
      max: maxX,
      splitLine: { show: true, lineStyle: { type: 'dashed', color: '#e8e8e8' } },
      axisLine: { lineStyle: { color: '#666' } },
    },
    yAxis: {
      name: t('charts.volcano.negLog10P'),
      nameLocation: 'center' as const,
      nameGap: 50,
      nameTextStyle: { fontSize: 13 },
      min: 0,
      max: maxY,
      splitLine: { show: true, lineStyle: { type: 'dashed', color: '#e8e8e8' } },
      axisLine: { lineStyle: { color: '#666' } },
    },
    toolbox: {
      right: 10,
      feature: {
        saveAsImage: {
          title: t('charts.heatmap.saveImage'),
          pixelRatio: 2,
        },
      },
    },
    legend: {
      data: [upLabel, downLabel, nsLabel],
      bottom: 0,
      textStyle: { fontSize: 12 },
    },
    series: [
      {
        ...makeSeries(nsLabel, '#c0c4cc', notSignificant),
        markLine: {
          silent: true,
          symbol: 'none',
          animation: false,
          lineStyle: { type: 'dashed', color: '#999', width: 1.5 },
          label: { fontSize: 10, color: '#666' },
          data: [
            { xAxis: 1, label: { formatter: t('charts.volcano.log2FCThreshold'), position: 'insideEndTop' } },
            { xAxis: -1, label: { formatter: t('charts.volcano.log2FCThresholdNeg'), position: 'insideEndTop' } },
            { yAxis: p05Threshold, label: { formatter: t('charts.volcano.pThreshold'), position: 'insideEndTop' } },
          ],
        },
      },
      makeSeries(upLabel, '#e74c3c', upRegulated),
      makeSeries(downLabel, '#3498db', downRegulated),
    ],
  }
}

function initChart() {
  if (!chartRef.value) return

  if (!chartInstance) {
    chartInstance = echarts.init(chartRef.value, undefined, {
      devicePixelRatio: window.devicePixelRatio || 1,
    })
  }

  if (hasData.value) {
    chartInstance.setOption(buildOption(), { notMerge: true })
  }
}

function handleResize() {
  chartInstance?.resize()
}

onMounted(() => {
  initChart()
  window.addEventListener('resize', handleResize)
})

watch(() => props.data, () => {
  initChart()
}, { deep: true })

// Re-render on language change
watch(locale, () => {
  initChart()
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  if (chartInstance) {
    chartInstance.dispose()
    chartInstance = null
  }
})
</script>

<template>
  <div class="volcano-container">
    <div v-if="!hasData" class="no-data">
      <el-empty :description="t('charts.volcano.noData')" />
    </div>
    <div v-else ref="chartRef" class="volcano-chart" />
    <p class="volcano-caption" v-if="data.comparison_label">
      {{ t('charts.volcano.comparison') }}: {{ data.comparison_label }}
    </p>
  </div>
</template>

<style scoped>
.volcano-container {
  width: 100%;
}

.volcano-chart {
  width: 100%;
  height: 480px;
}

.volcano-caption {
  text-align: center;
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
}

.no-data {
  padding: 20px;
}
</style>
