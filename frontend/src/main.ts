import { createApp } from 'vue'
import { createPinia } from 'pinia'
import './style.css'
import App from './App.vue'
import router from './router'

const app = createApp(App)

app.config.errorHandler = (err, _instance, info) => {
  console.error('Erro global capturado:', err, info)
  if (!import.meta.env.DEV && router.currentRoute.value.name !== 'erro') {
    router.push({ name: 'erro' })
  }
}

app.use(createPinia())
app.use(router)
app.mount('#app')

// Captura global do evento beforeinstallprompt para PWA
declare global {
  interface Window {
    deferredPwaPrompt?: any
  }
}

window.addEventListener('beforeinstallprompt', (e: Event) => {
  e.preventDefault()
  window.deferredPwaPrompt = e
})

// Registro do Service Worker PWA
if ('serviceWorker' in navigator) {
  window.addEventListener('load', () => {
    navigator.serviceWorker.register('/sw.js').catch((err) => {
      console.warn('Falha ao registrar Service Worker PWA:', err)
    })
  })
}

