import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { fileURLToPath, URL } from 'node:url'

const apiProxy = {
  target: 'http://localhost:8000',
  bypass(req: any) {
    if (req.headers.accept?.includes('text/html')) {
      return '/index.html'
    }
  },
}

export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url)),
    },
  },
  server: {
    host: true,
    port: 5173,
    allowedHosts: true,
    proxy: {
      '/auth': apiProxy,
      '/usuarios': apiProxy,
      '/motos': apiProxy,
      '/categorias': apiProxy,
      '/lancamentos': apiProxy,
      '/abastecimentos': apiProxy,
      '/manutencoes': apiProxy,
      '/indicadores': apiProxy,
      '/metas': apiProxy,
      '/cofres': apiProxy,
      '/visao-mes': apiProxy,
      '/inteligencia': apiProxy,
      '/assinaturas': apiProxy,
      '/saude': apiProxy,
      '/webhook': apiProxy,
    },
  },
})
