/**
 * Vue Router configuration for the ncRNA database.
 */
import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      name: 'home',
      component: () => import('@/views/HomePage.vue'),
    },
    {
      path: '/browse',
      name: 'browse',
      component: () => import('@/views/BrowsePage.vue'),
    },
    {
      path: '/ncrna/:id',
      name: 'ncrna-detail',
      component: () => import('@/views/DetailPage.vue'),
      props: true,
    },
    {
      path: '/download',
      name: 'download',
      component: () => import('@/views/DownloadPage.vue'),
    },
  ],
})

export default router
