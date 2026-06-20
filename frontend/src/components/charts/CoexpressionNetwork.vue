<script setup lang="ts">
/**
 * Co-expression network visualization using Cytoscape.js.
 * Displays ncRNA–target gene interactions as an interactive network graph.
 */
import { onMounted, onUnmounted, ref, watch, computed } from 'vue'
import { useI18n } from 'vue-i18n'
import cytoscape, { type Core } from 'cytoscape'
import type { NetworkResponse } from '@/types'

const { t, locale } = useI18n()

const props = defineProps<{
  network: NetworkResponse
}>()

const containerRef = ref<HTMLDivElement>()
let cy: Core | null = null
let resizeObserver: ResizeObserver | null = null
const activeTooltips = new Set<{ el: HTMLElement; handler: (e: MouseEvent) => void }>()

const hasData = computed(() => props.network?.nodes?.length > 0)

function createTooltip(content: string, event: MouseEvent): HTMLElement {
  const el = document.createElement('div')
  el.className = 'cy-tooltip'
  el.innerHTML = content
  el.style.cssText = `
    position: fixed;
    background: rgba(44, 62, 80, 0.94);
    color: #fff;
    padding: 8px 12px;
    border-radius: 6px;
    font-size: 12px;
    line-height: 1.5;
    pointer-events: none;
    z-index: 10000;
    box-shadow: 0 2px 8px rgba(0,0,0,0.3);
    white-space: nowrap;
  `
  el.style.left = (event.clientX + 14) + 'px'
  el.style.top = (event.clientY - 10) + 'px'
  document.body.appendChild(el)
  return el
}

function removeTooltip(el: HTMLElement, handler: (e: MouseEvent) => void) {
  if (el.parentNode) {
    document.body.removeChild(el)
  }
  document.removeEventListener('mousemove', handler)
  activeTooltips.delete({ el, handler })
}

function cleanupAllTooltips() {
  for (const td of activeTooltips) {
    if (td.el.parentNode) {
      document.body.removeChild(td.el)
    }
    document.removeEventListener('mousemove', td.handler)
  }
  activeTooltips.clear()
}

function initCytoscape() {
  if (!containerRef.value || !hasData.value) return

  // Destroy previous instance
  if (cy) {
    cleanupAllTooltips()
    cy.destroy()
    cy = null
  }

  const elements = [
    ...props.network.nodes.map(n => ({
      data: {
        id: n.id,
        label: n.label,
        type: n.type,
        score: n.score,
      },
    })),
    ...props.network.edges.map(e => ({
      data: {
        id: `${e.source}_${e.target}`,
        source: e.source,
        target: e.target,
        weight: e.weight,
        correlation: e.correlation,
      },
    })),
  ]

  // Choose layout based on network size
  const nodeCount = props.network.nodes.length
  const isStar = nodeCount <= 10
    && props.network.nodes.filter(n => n.type === 'ncrna').length === 1

  cy = cytoscape({
    container: containerRef.value,
    elements,
    style: [
      // Default node style
      {
        selector: 'node',
        style: {
          'background-color': '#3498db',
          'label': 'data(label)',
          'font-size': '11px',
          'color': '#2c3e50',
          'text-valign': 'bottom',
          'text-halign': 'center',
          'text-wrap': 'wrap',
          'text-max-width': '100px',
          'border-width': 2,
          'border-color': '#fff',
        },
      },
      // ncRNA node (center)
      {
        selector: 'node[type="ncrna"]',
        style: {
          'background-color': '#e74c3c',
          'width': 40,
          'height': 40,
          'font-weight': 'bold',
          'font-size': '13px',
          'border-width': 3,
          'border-color': '#c0392b',
        },
      },
      // Gene nodes (targets)
      {
        selector: 'node[type="gene"]',
        style: {
          'background-color': '#3498db',
          'width': 'mapData(score, 0.3, 1, 20, 35)',
          'height': 'mapData(score, 0.3, 1, 20, 35)',
          'border-color': '#2980b9',
        },
      },
      // Edges
      {
        selector: 'edge',
        style: {
          'width': 'mapData(correlation, 0.3, 1, 1, 5)',
          'line-color': '#95a5a6',
          'target-arrow-color': '#95a5a6',
          'target-arrow-shape': 'triangle',
          'curve-style': 'bezier',
          'opacity': 0.7,
        },
      },
      // Hover state
      {
        selector: 'node:hover',
        style: {
          'border-color': '#f39c12',
          'border-width': 3,
          'border-opacity': 1,
        },
      },
      {
        selector: 'edge:hover',
        style: {
          'line-color': '#f39c12',
          'target-arrow-color': '#f39c12',
          'opacity': 1,
          'width': 6,
        },
      },
    ],
    layout: isStar
      ? {
          name: 'concentric',
          concentric: (node: any) => (node.data('type') === 'ncrna' ? 2 : 1),
          minNodeSpacing: 60,
          animate: true,
          animationDuration: 800,
        }
      : {
          name: 'cose',
          animate: true,
          animationDuration: 1000,
          nodeRepulsion: () => 8000,
          idealEdgeLength: () => 120,
          gravity: 0.3,
          numIter: 1000,
          initialTemp: 200,
        },
    wheelSensitivity: 0.3,
    minZoom: 0.3,
    maxZoom: 3,
  })

  // ── Tooltip on hover ──────────────────────────────────────────
  cy.on('mouseover', 'node', (event) => {
    const node = event.target
    const data = node.data()
    const typeLabel = data.type === 'ncrna'
      ? `<span style="color:#e74c3c">● ${t('charts.network.ncrna')}</span>`
      : `<span style="color:#3498db">● ${t('charts.network.targetGene')}</span>`
    const html = `<strong>${data.label}</strong><br/>${typeLabel}<br/>${t('charts.network.score')}: ${(data.score || 0).toFixed(3)}`
    const tooltip = createTooltip(html, event.originalEvent as MouseEvent)

    const moveHandler = (e: MouseEvent) => {
      tooltip.style.left = (e.clientX + 14) + 'px'
      tooltip.style.top = (e.clientY - 10) + 'px'
    }
    document.addEventListener('mousemove', moveHandler)

    const td = { el: tooltip, handler: moveHandler }
    activeTooltips.add(td)
    ;(node as any)._tooltipData = td
  })

  cy.on('mouseout', 'node', (event) => {
    const node = event.target
    const td = (node as any)._tooltipData
    if (td) {
      removeTooltip(td.el, td.handler)
      ;(node as any)._tooltipData = null
    }
  })

  // Tap to highlight neighbors
  cy.on('tap', 'node', (event) => {
    if (!cy) return
    const node = event.target
    const neighborhood = node.closedNeighborhood()
    cy.elements().removeClass('dimmed')
    cy.elements().difference(neighborhood).addClass('dimmed')
  })

  cy.on('tap', (event) => {
    if (!cy) return
    if (event.target === cy) {
      cy.elements().removeClass('dimmed')
    }
  })
}

function handleResize() {
  if (cy && containerRef.value) {
    cy.resize()
    cy.fit(undefined, 30)
  }
}

onMounted(() => {
  initCytoscape()

  // Observe container size changes
  if (containerRef.value) {
    resizeObserver = new ResizeObserver(() => {
      handleResize()
    })
    resizeObserver.observe(containerRef.value)
  }

  window.addEventListener('resize', handleResize)
})

watch(() => props.network, () => {
  initCytoscape()
}, { deep: true })

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  if (resizeObserver) {
    resizeObserver.disconnect()
    resizeObserver = null
  }
  cleanupAllTooltips()
  if (cy) {
    cy.destroy()
    cy = null
  }
})
</script>

<template>
  <div class="network-container">
    <div v-if="!hasData" class="no-data">
      <el-empty :description="t('charts.network.noData')" />
    </div>
    <div v-else class="network-wrapper">
      <div ref="containerRef" class="network-canvas" />
      <div class="network-legend">
        <span class="legend-item">
          <span class="dot" style="background: #e74c3c" /> {{ t('charts.network.ncrna') }}
        </span>
        <span class="legend-item">
          <span class="dot" style="background: #3498db" /> {{ t('charts.network.targetGene') }}
        </span>
        <span class="legend-item">
          <span class="dot" style="background: #95a5a6" /> {{ t('charts.network.correlation') }}
        </span>
        <span class="legend-hint">{{ t('charts.network.clickHint') }}</span>
      </div>
    </div>
  </div>
</template>

<style scoped>
.network-container {
  width: 100%;
}

.network-wrapper {
  position: relative;
}

.network-canvas {
  width: 100%;
  height: 520px;
  border: 1px solid #e4e7ed;
  border-radius: 6px;
  background: #fafbfc;
}

.network-legend {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-top: 10px;
  flex-wrap: wrap;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 12px;
  color: #666;
}

.dot {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  display: inline-block;
}

.legend-hint {
  font-size: 11px;
  color: #aaa;
  margin-left: auto;
}

.no-data {
  padding: 20px;
}
</style>

<!-- Global styles for dimmed elements and tooltip (can't be scoped) -->
<style>
/* Dimmed style for non-neighborhood nodes on tap */
.dimmed {
  opacity: 0.25;
  transition: opacity 0.2s ease;
}
</style>
