<script setup lang="ts">
/**
 * Application footer with links and attribution.
 */
import { useI18n } from 'vue-i18n'
const { t } = useI18n()
</script>

<template>
  <el-footer class="app-footer">
    <div class="footer-content">
      <div class="footer-section">
        <h4>{{ t('common.appTitle') }}</h4>
        <p>{{ t('footer.description') }}</p>
      </div>
      <div class="footer-section">
        <h4>{{ t('footer.links') }}</h4>
        <ul>
          <li><a href="https://www.ncbi.nlm.nih.gov/geo/" target="_blank">GEO</a></li>
          <li><a href="https://www.ncbi.nlm.nih.gov/sra" target="_blank">SRA</a></li>
          <li><a href="https://rnacentral.org/" target="_blank">RNAcentral</a></li>
          <li><a href="https://www.genome.jp/kegg/" target="_blank">KEGG</a></li>
        </ul>
      </div>
      <div class="footer-section">
        <h4>{{ t('footer.about') }}</h4>
        <p>{{ t('footer.aboutText') }}</p>
      </div>
    </div>
    <div class="footer-bottom">
      <p>{{ t('footer.copyright') }}</p>
    </div>
  </el-footer>
</template>

<style scoped>
.app-footer {
  background: #2c3e50;
  color: #ecf0f1;
  padding: 30px 20px 15px;
  margin-top: 40px;
}

.footer-content {
  display: flex;
  gap: 40px;
  max-width: 1400px;
  margin: 0 auto;
  flex-wrap: wrap;
}

.footer-section {
  flex: 1;
  min-width: 220px;
}

.footer-section h4 {
  color: #fff;
  margin-bottom: 10px;
  font-size: 16px;
}

.footer-section p {
  font-size: 13px;
  line-height: 1.6;
  color: #bdc3c7;
}

.footer-section ul {
  list-style: none;
  padding: 0;
}

.footer-section ul li {
  margin-bottom: 6px;
}

.footer-section a {
  color: #3498db;
  text-decoration: none;
  font-size: 13px;
}

.footer-section a:hover {
  text-decoration: underline;
}

.footer-bottom {
  text-align: center;
  margin-top: 20px;
  padding-top: 15px;
  border-top: 1px solid #34495e;
  font-size: 12px;
  color: #7f8c8d;
}
</style>
