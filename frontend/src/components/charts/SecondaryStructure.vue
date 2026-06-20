<script setup lang="ts">
/**
 * RNA Secondary Structure visualization using SVG.
 * Parses dot-bracket notation and renders nucleotides as a grid with arc connections
 * showing base-pairing interactions.
 */
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'

const { t } = useI18n()

const props = defineProps<{
  sequence: string
  dotBracket: string
}>()

interface Pair {
  open: number
  close: number
  depth: number
}

/**
 * Parse dot-bracket notation into base-pair positions.
 * Supports: . (unpaired), ( ) [ ] { } < > (paired)
 */
function parsePairs(db: string): Pair[] {
  const pairs: Pair[] = []
  const bracketPairs: [string, string][] = [
    ['(', ')'], ['[', ']'], ['{', '}'], ['<', '>'],
  ]
  const openSet = new Set(bracketPairs.map(([o]) => o))
  const closeMap = new Map(bracketPairs.map(([o, c]) => [c, o]))
  const stacks = new Map<string, number[]>(bracketPairs.map(([o]) => [o, []]))

  for (let i = 0; i < db.length; i++) {
    const ch = db[i]
    if (openSet.has(ch)) {
      stacks.get(ch)!.push(i)
    } else if (closeMap.has(ch)) {
      const openCh = closeMap.get(ch)!
      const stack = stacks.get(openCh)!
      if (stack.length > 0) {
        const open = stack.pop()!
        pairs.push({ open, close: i, depth: 0 })
      }
    }
  }

  // Calculate nesting depth (how many pairs enclose each pair)
  for (const pair of pairs) {
    let depth = 0
    for (const other of pairs) {
      if (other.open < pair.open && other.close > pair.close) {
        depth++
      }
    }
    pair.depth = depth
  }

  return pairs.sort((a, b) => a.open - b.open)
}

const pairs = computed(() => parsePairs(props.dotBracket))

// Layout parameters
const CHAR_W = 15
const CHAR_H = 20
const ROW_H = CHAR_H + 14
const PADDING_LEFT = 45
const PADDING_TOP = 25
const PADDING_BOTTOM = 80
const CHARS_PER_ROW = 60

// Break sequence into rows
const rows = computed(() => {
  const r: string[] = []
  for (let i = 0; i < props.sequence.length; i += CHARS_PER_ROW) {
    r.push(props.sequence.slice(i, i + CHARS_PER_ROW))
  }
  return r
})

const svgWidth = computed(() => {
  const rowLen = Math.min(props.sequence.length, CHARS_PER_ROW)
  return rowLen * CHAR_W + PADDING_LEFT + 30
})

const svgHeight = computed(() => {
  return rows.value.length * ROW_H + PADDING_TOP + PADDING_BOTTOM
})

// Nucleotide colors
const baseColors: Record<string, string> = {
  A: '#e74c3c', // red — Adenine
  U: '#3498db', // blue — Uracil
  G: '#f39c12', // orange — Guanine
  C: '#2ecc71', // green — Cytosine
  T: '#9b59b6', // purple — Thymine (unusual in RNA)
}

// Which positions are paired
const pairedPositions = computed(() => {
  const set = new Set<number>()
  for (const p of pairs.value) {
    set.add(p.open)
    set.add(p.close)
  }
  return set
})

// GC content
const gcContent = computed(() => {
  const gc = props.sequence.split('').filter(c => c === 'G' || c === 'C').length
  return ((gc / props.sequence.length) * 100).toFixed(1)
})

// Base composition
const composition = computed(() => {
  const counts: Record<string, number> = { A: 0, U: 0, G: 0, C: 0 }
  for (const ch of props.sequence) {
    if (ch in counts) counts[ch]++
  }
  return counts
})

// Arc path generator for within-row pairs
function arcPath(
  x1: number, y1: number, x2: number, y2: number,
  depth: number, sameRow: boolean,
): string {
  const midX = (x1 + x2) / 2
  const arcH = Math.min(35 + depth * 10, 140)
  const midY = Math.min(y1, y2) - arcH

  if (sameRow) {
    // Simple quadratic bezier arc above the row
    return `M ${x1} ${y1} Q ${midX} ${midY} ${x2} ${y2}`
  } else {
    // Cross-row: smooth curve with control points
    const ctrlY = Math.min(y1, y2) - 25
    const ctrlX1 = x1
    const ctrlX2 = x2
    return `M ${x1} ${y1} C ${ctrlX1} ${ctrlY}, ${ctrlX2} ${ctrlY}, ${x2} ${y2}`
  }
}

function downloadStructureFile() {
  const text = `>sequence\n${props.sequence}\n>structure (dot-bracket)\n${props.dotBracket}`
  const blob = new Blob([text], { type: 'text/plain' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = 'secondary_structure.txt'
  a.click()
  URL.revokeObjectURL(url)
}
</script>

<template>
  <div class="structure-container">
    <!-- Summary stats -->
    <div class="structure-stats">
      <div class="stat-item">
        <span class="stat-label">{{ t('detail.structure.sequenceLength') }}</span>
        <span class="stat-value">{{ sequence.length }} nt</span>
      </div>
      <div class="stat-item">
        <span class="stat-label">{{ t('detail.structure.basePairs') }}</span>
        <span class="stat-value">{{ pairs.length }}</span>
      </div>
      <div class="stat-item">
        <span class="stat-label">{{ t('detail.structure.gcContent') }}</span>
        <span class="stat-value">{{ gcContent }}%</span>
      </div>
      <div class="stat-item" v-for="(count, base) in composition" :key="base">
        <span class="stat-label">{{ base }}</span>
        <span class="stat-value" :style="{ color: baseColors[base] }">{{ count }}</span>
      </div>
    </div>

    <!-- Dot-bracket preview -->
    <div class="db-preview">
      <span class="db-label">{{ t('detail.structure.structureNotation') }}:</span>
      <code class="db-text">{{ dotBracket.length > 100 ? dotBracket.slice(0, 100) + '...' : dotBracket }}</code>
    </div>

    <!-- Scrollable SVG container -->
    <div class="svg-scroll-wrapper">
      <svg
        :width="svgWidth"
        :height="svgHeight"
        class="structure-svg"
        :viewBox="`0 0 ${svgWidth} ${svgHeight}`"
        xmlns="http://www.w3.org/2000/svg"
      >
        <!-- Background grid -->
        <defs>
          <pattern id="grid" width="15" height="34" patternUnits="userSpaceOnUse">
            <rect width="15" height="34" fill="none" stroke="#f0f0f0" stroke-width="0.5" />
          </pattern>
        </defs>

        <!-- Draw base-pair arcs (behind characters) -->
        <g class="arcs">
          <path
            v-for="(pair, idx) in pairs"
            :key="'arc-' + idx"
            :d="(() => {
              const row1 = Math.floor(pair.open / CHARS_PER_ROW)
              const row2 = Math.floor(pair.close / CHARS_PER_ROW)
              const col1 = pair.open % CHARS_PER_ROW
              const col2 = pair.close % CHARS_PER_ROW
              const x1 = PADDING_LEFT + col1 * CHAR_W + CHAR_W / 2
              const x2 = PADDING_LEFT + col2 * CHAR_W + CHAR_W / 2
              const y1 = PADDING_TOP + row1 * ROW_H + CHAR_H
              const y2 = PADDING_TOP + row2 * ROW_H + CHAR_H
              return arcPath(x1, y1, x2, y2, pair.depth, row1 === row2)
            })()"
            fill="none"
            :stroke="`hsla(${200 + pair.depth * 25}, 70%, 50%, 0.55)`"
            :stroke-width="1.2 + pair.depth * 0.1"
            stroke-linecap="round"
          />
        </g>

        <!-- Characters row by row -->
        <g v-for="(row, rowIdx) in rows" :key="'row-' + rowIdx">
          <text
            v-for="(char, colIdx) in row"
            :key="'ch-' + colIdx"
            :x="PADDING_LEFT + colIdx * CHAR_W + CHAR_W / 2"
            :y="PADDING_TOP + rowIdx * ROW_H + CHAR_H"
            text-anchor="middle"
            :font-size="13"
            font-family="'Courier New', 'Consolas', monospace"
            :fill="baseColors[char] || '#333'"
            :font-weight="pairedPositions.has(rowIdx * CHARS_PER_ROW + colIdx) ? 'bold' : 'normal'"
            :opacity="pairedPositions.has(rowIdx * CHARS_PER_ROW + colIdx) ? 1 : 0.8"
            dominant-baseline="alphabetic"
          >
            {{ char }}
          </text>

          <!-- Row position marker -->
          <text
            :x="PADDING_LEFT - 8"
            :y="PADDING_TOP + rowIdx * ROW_H + CHAR_H"
            text-anchor="end"
            font-size="10"
            fill="#aaa"
            font-family="'Courier New', monospace"
            dominant-baseline="alphabetic"
          >
            {{ rowIdx * CHARS_PER_ROW + 1 }}
          </text>
        </g>

        <!-- 5' and 3' labels -->
        <text
          :x="PADDING_LEFT - 8"
          :y="PADDING_TOP - 8"
          text-anchor="end"
          font-size="12"
          font-weight="bold"
          fill="#e74c3c"
          font-family="sans-serif"
        >
          5′
        </text>
        <text
          :x="PADDING_LEFT - 8"
          :y="svgHeight - PADDING_BOTTOM + 20"
          text-anchor="end"
          font-size="12"
          font-weight="bold"
          fill="#3498db"
          font-family="sans-serif"
        >
          3′
        </text>
      </svg>
    </div>

    <!-- Legend -->
    <div class="structure-legend">
      <span class="legend-item" v-for="(color, base) in baseColors" :key="base">
        <span class="color-dot" :style="{ background: color }" />
        <span class="legend-base">{{ base }}</span>
      </span>
      <span class="legend-divider">|</span>
      <span class="legend-item">
        <span class="color-dot paired-dot" />
        <span class="legend-base">{{ t('detail.structure.paired') }}</span>
      </span>
      <span class="legend-item">
        <span class="color-dot unpaired-dot" />
        <span class="legend-base">{{ t('detail.structure.unpaired') }}</span>
      </span>
    </div>

    <!-- Download -->
    <div class="structure-actions">
      <el-button size="small" type="primary" @click="downloadStructureFile">
        {{ t('detail.structure.downloadStructure') }}
      </el-button>
    </div>
  </div>
</template>

<style scoped>
.structure-container {
  width: 100%;
}

/* Stats row */
.structure-stats {
  display: flex;
  gap: 20px;
  flex-wrap: wrap;
  margin-bottom: 12px;
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  background: #f5f7fa;
  border-radius: 6px;
  padding: 6px 14px;
  min-width: 60px;
}

.stat-label {
  font-size: 11px;
  color: #909399;
  text-transform: uppercase;
}

.stat-value {
  font-size: 16px;
  font-weight: 700;
  color: #2c3e50;
}

/* Dot-bracket preview */
.db-preview {
  display: flex;
  align-items: baseline;
  gap: 8px;
  margin-bottom: 14px;
  font-size: 13px;
}

.db-label {
  font-weight: 600;
  color: #555;
  white-space: nowrap;
}

.db-text {
  font-family: 'Courier New', 'Consolas', monospace;
  font-size: 12px;
  background: #f0f2f5;
  padding: 3px 8px;
  border-radius: 4px;
  word-break: break-all;
  color: #2c3e50;
}

/* Scrollable SVG wrapper */
.svg-scroll-wrapper {
  overflow-x: auto;
  overflow-y: auto;
  max-height: 600px;
  border: 1px solid #e4e7ed;
  border-radius: 6px;
  background: #fdfdfd;
}

.structure-svg {
  display: block;
  min-width: 100%;
}

/* Legend */
.structure-legend {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-top: 12px;
  flex-wrap: wrap;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 4px;
}

.color-dot {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  display: inline-block;
}

.paired-dot {
  border: 2px solid #333;
  background: transparent;
}

.unpaired-dot {
  border: 1px solid #ccc;
  background: transparent;
}

.legend-base {
  font-size: 12px;
  color: #555;
}

.legend-divider {
  color: #ddd;
  font-size: 14px;
}

/* Actions */
.structure-actions {
  margin-top: 14px;
}
</style>
