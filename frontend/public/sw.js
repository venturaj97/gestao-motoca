const CACHE_NAME = 'gestao-motoca-v1'
const ASSETS_TO_CACHE = [
  '/',
  '/index.html',
  '/manifest.webmanifest',
  '/favicon.svg',
  '/pwa-192x192.png',
  '/pwa-512x512.png',
  '/apple-touch-icon.png'
]

// Instalação do Service Worker
self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => {
      return cache.addAll(ASSETS_TO_CACHE)
    }).then(() => self.skipWaiting())
  )
})

// Ativação e limpeza de caches antigos
self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((cacheNames) => {
      return Promise.all(
        cacheNames
          .filter((name) => name !== CACHE_NAME)
          .map((name) => caches.delete(name))
      )
    }).then(() => self.clients.claim())
  )
})

// Interceptação de requisições (Fetch)
self.addEventListener('fetch', (event) => {
  const url = new URL(event.request.url)

  // Requisições para API do backend devem ser sempre Network-Only / Network-First
  if (
    url.pathname.startsWith('/api') ||
    url.pathname.startsWith('/auth') ||
    url.pathname.startsWith('/usuarios') ||
    url.pathname.startsWith('/motos') ||
    url.pathname.startsWith('/lancamentos') ||
    url.pathname.startsWith('/abastecimentos') ||
    url.pathname.startsWith('/manutencoes') ||
    url.pathname.startsWith('/metas') ||
    url.pathname.startsWith('/cofres') ||
    url.pathname.startsWith('/inteligencia') ||
    url.pathname.startsWith('/assinaturas') ||
    url.pathname.startsWith('/indicadores') ||
    url.pathname.startsWith('/visao-mes') ||
    url.pathname.startsWith('/categorias')
  ) {
    return
  }

  // Requisições navegacionais ou de assets estáticos
  event.respondWith(
    caches.match(event.request).then((cachedResponse) => {
      if (cachedResponse) {
        // Tenta atualizar o cache em background
        fetch(event.request).then((networkResponse) => {
          if (networkResponse && networkResponse.status === 200) {
            caches.open(CACHE_NAME).then((cache) => cache.put(event.request, networkResponse))
          }
        }).catch(() => {/* falha silenciosa se offline */})

        return cachedResponse
      }

      return fetch(event.request).then((networkResponse) => {
        if (
          !networkResponse ||
          networkResponse.status !== 200 ||
          networkResponse.type !== 'basic'
        ) {
          return networkResponse
        }

        const responseToCache = networkResponse.clone()
        caches.open(CACHE_NAME).then((cache) => {
          cache.put(event.request, responseToCache)
        })

        return networkResponse
      })
    })
  )
})
