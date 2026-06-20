<script setup lang="ts">
/**
 * Expression heatmap visualization using ECharts.
 * Displays ncRNA expression values across tissues/conditions as a color-coded matrix.
 */
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import * as echarts from 'echarts/core'
import { HeatmapChart } from 'echarts/charts'
import {
  TooltipComponent,
  GridComponent,
  VisualMapComponent,
  ToolboxComponent,
  DataZoomComponent,
} from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'
import type { ExpressionMatrix } from '@/types'

const { t, locale } = useI18n()

echarts.use([
  HeatmapChart,
  TooltipComponent,
  GridComponent,
  VisualMapComponent,
  ToolboxComponent,
  DataZoomComponent,
  CanvasRenderer,
])

const props = defineProps<{
  matrix: ExpressionMatrix
}>()

const chartRef = ref<HTMLDivElement>()
let chartInstance: echarts.ECharts | null = null

const hasData = computed(() => {
  const m = props.matrix
  if (!m || !m.ncRNA_names?.length || !m.tissues?.length) return false
  // Check if there's at least one non-null value
  return m.values?.some(row => row?.some(v => v != null)) ?? false
})

const chartHeight = computed(() => {
  const rows = props.matrix?.ncRNA_names?.length || 0
  // Each row ~28px, plus header and colorbar
  return Math.max(300, rows * 30 + 140)
})

function buildOption() {
  const { ncRNA_names, tissues, values } = props.matrix

  // Build heatmap data: [xIndex, yIndex, value]
  const data: [number, number, number][] = []
  let minVal = Infinity
  let maxVal = -Infinity

  for (let i = 0; i < ncRNA_names.length; i++) {
    const row = values[i]
    if (!row) continue
    for (let j = 0; j < tissues.length; j++) {
      const val = row[j]
      if (val != null && !isNaN(val)) {
        data.push([j, i, val])
        if (val < minVal) minVal = val
        if (val > maxVal) maxVal = val
      }
    }
  }

  // Fallback values when no data
  if (minVal === Infinity) minVal = 0
  if (maxVal === -Infinity) maxVal = 100

  // Ensure min < max for the visualMap
  if (minVal === maxVal) {
    minVal = Math.max(0, minVal - 1)
    maxVal = maxVal + 1
  }

  const showLabels = ncRNA_names.length <= 25 && tissues.length <= 15

  return {
    tooltip: {
      position: 'top',
      backgroundColor: 'rgba(44, 62, 80, 0.92)',
      borderColor: '#2c3e50',
      textStyle: { color: '#fff', fontSize: 13 },
      formatter: (params: any) => {
        const d = params.data
        if (!d || d.length < 3 || d[2] == null) return ''
        const name = ncRNA_names[d[1]] || 'Unknown'
        const tissue = tissues[d[0]] || 'Unknown'
        return `<strong>${name}</strong><br/>
                <span style="color:#bdc3c7">${t('charts.heatmap.tissue')}:</span> ${tissue}<br/>
                <span style="color:#bdc3c7">${t('charts.heatmap.expression')}:</span> <strong>${d[2]} FPKM</strong>`
      },
    },
    grid: {
      left: '16%',
      right: '8%',
      bottom: '14%',
      top: '4%',
      containLabel: false,
    },
    xAxis: {
      type: 'category' as const,
      data: tissues,
      splitArea: { show: true },
      axisLabel: {
        rotate: tissues.length > 8 ? 45 : 0,
        fontSize: 11,
        color: '#555',
      },
      axisTick: { show: false },
    },
    yAxis: {
      type: 'category' as const,
      data: ncRNA_names,
      splitArea: { show: true },
      axisLabel: {
        fontSize: 11,
        color: '#555',
        width: 130,
        overflow: 'truncate',
        ellipsis: '...',
      },
      axisTick: { show: false },
    },
    visualMap: {
      show: true,
      min: minVal,
      max: maxVal,
      calculable: true,
      orient: 'horizontal' as const,
      left: 'center',
      bottom: '0%',
      itemWidth: 18,
      itemHeight: 140,
      textStyle: { color: '#555', fontSize: 11 },
      inRange: {
        color: [
          '#313695', '#4575b4', '#74add1', '#abd9e9',
          '#e0f3f8', '#ffffbf', '#fee090', '#fdae61',
          '#f46d43', '#d73027', '#a50026',
        ],
      },
      text: [t('charts.heatmap.high'), t('charts.heatmap.low')],
    },
    toolbox: {
      right: 10,
      top: 5,
      feature: {
        saveAsImage: {
          title: t('charts.heatmap.saveImage'),
          pixelRatio: 2,
        },
      },
    },
    dataZoom: ncRNA_names.length > 20
      ? [
          {
            type: 'slider' as const,
            yAxisIndex: 0,
            start: 0,
            end: Math.min(100, (20 / ncRNA_names.length) * 100),
            width: 20,
            right: 4,
          },
        ]
      : [],
    series: [
      {
        name: 'Expression',
        type: 'heatmap' as const,
        data,
        label: {
          show: showLabels,
          fontSize: 10,
          color: '#333',
        },
        emphasis: {
          itemStyle: {
            shadowBlur: 10,
            shadowColor: 'rgba(0, 0, 0, 0.4)',
          },
        },
      },
    ],
  }
}

function initChart() {
  if (!chartRef.value || !hasData.value) return

  if (!chartInstance) {
    chartInstance = echarts.init(chartRef.value, undefined, {
      devicePixelRatio: window.devicePixelRatio || 1,
    })
  }

  chartInstance.setOption(buildOption(), { notMerge: true })
}

function handleResize() {
  chartInstance?.resize()
}

onMounted(() => {
  initChart()
  window.addEventListener('resize', handleResize)
})

watch(() => props.matrix, () => {
  requestAnimationFrame(() => { initChart() })
}, { deep: true })

// Re-render on language change
watch(locale, () => {
  requestAnimationFrame(() => { initChart() })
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
  <div class="heatmap-container">
    <div v-if="!hasData" class="no-data">
      <el-empty :description="t('charts.heatmap.noData')" />
    </div>
    <div
      v-else
      ref="chartRef"
      class="heatmap-chart"
      :style="{ height: chartHeight + 'px' }"
    />
  </div>
</template>

<style scoped>
.heatmap-container {
  width: 100%;
}

.heatmap-chart {
  width: 100%;
  min-height: 300px;
}

.no-data {
  padding: 20px;
}
</style>
