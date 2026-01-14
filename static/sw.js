/**
 * Service Worker for Gram Suraksha
 * Enables offline functionality and PWA features
 */

const CACHE_VERSION = 'v1.0';
const CACHE_NAME = `gram-suraksha-${CACHE_VERSION}`;

// Files to cache on install
const CRITICAL_ASSETS = [
  '/',
  '/issues/',
  '/report/',
  '/profile/',
  '/change-password/',
  '/login/',
  '/static/css/main.css',
  '/static/js/main.js',
  '/manifest.json'
];

// Install event - cache critical assets
self.addEventListener('install', (event) => {
  console.log('🔧 Service Worker Installing...');
  
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then((cache) => {
        console.log('📦 Caching critical assets...');
        return cache.addAll(CRITICAL_ASSETS);
      })
      .then(() => {
        console.log('✅ Service Worker Installed Successfully');
        return self.skipWaiting();
      })
      .catch((err) => console.error('❌ Install Error:', err))
  );
});

// Activate event - clean up old caches
self.addEventListener('activate', (event) => {
  console.log('🚀 Service Worker Activating...');
  
  event.waitUntil(
    caches.keys()
      .then((cacheNames) => {
        return Promise.all(
          cacheNames.map((cacheName) => {
            if (cacheName !== CACHE_NAME && cacheName.startsWith('gram-suraksha')) {
              console.log(`🗑️ Deleting old cache: ${cacheName}`);
              return caches.delete(cacheName);
            }
          })
        );
      })
      .then(() => self.clients.claim())
      .then(() => console.log('✅ Service Worker Activated'))
  );
});

// Fetch event - network first, fallback to cache
self.addEventListener('fetch', (event) => {
  const { request } = event;
  const url = new URL(request.url);

  // Don't cache API requests with credentials
  if (request.url.includes('/api/')) {
    event.respondWith(
      fetch(request)
        .then((response) => response)
        .catch(() => caches.match(request))
    );
    return;
  }

  // Network first for navigation requests
  if (request.mode === 'navigate') {
    event.respondWith(
      fetch(request)
        .then((response) => {
          // Cache successful responses
          if (response.ok) {
            const cache_copy = response.clone();
            caches.open(CACHE_NAME).then((cache) => {
              cache.put(request, cache_copy);
            });
          }
          return response;
        })
        .catch(() => {
          // Return cached version or offline page
          return caches.match(request)
            .then((response) => response || caches.match('/offline.html'));
        })
    );
    return;
  }

  // Cache first for static assets
  if (request.destination === 'style' || 
      request.destination === 'script' || 
      request.destination === 'image') {
    event.respondWith(
      caches.match(request)
        .then((response) => {
          return response || fetch(request)
            .then((response) => {
              if (response.ok) {
                const cache_copy = response.clone();
                caches.open(CACHE_NAME).then((cache) => {
                  cache.put(request, cache_copy);
                });
              }
              return response;
            });
        })
        .catch(() => {
          // Return default fallback images
          if (request.destination === 'image') {
            return new Response(
              '<svg xmlns="http://www.w3.org/2000/svg"><rect fill="#ddd" width="100%" height="100%"/></svg>',
              { headers: { 'Content-Type': 'image/svg+xml' } }
            );
          }
        })
    );
    return;
  }

  // Default: network first, cache fallback
  event.respondWith(
    fetch(request)
      .then((response) => {
        if (response.ok) {
          const cache_copy = response.clone();
          caches.open(CACHE_NAME).then((cache) => {
            cache.put(request, cache_copy);
          });
        }
        return response;
      })
      .catch(() => caches.match(request))
  );
});

// Background sync for offline submissions
self.addEventListener('sync', (event) => {
  if (event.tag === 'sync-issues') {
    event.waitUntil(
      // Sync pending issues when connection is restored
      (async () => {
        try {
          const cache = await caches.open(CACHE_NAME);
          console.log('🔄 Syncing offline data...');
          // Implementation would sync pending reports
        } catch (err) {
          console.error('Sync failed:', err);
        }
      })()
    );
  }
});

// Push notifications
self.addEventListener('push', (event) => {
  const options = {
    body: event.data ? event.data.text() : 'New notification',
    icon: '/static/images/icon-192.png',
    badge: '/static/images/icon-192.png',
    tag: 'gram-suraksha',
    requireInteraction: false
  };

  event.waitUntil(
    self.registration.showNotification('Gram Suraksha', options)
  );
});

// Notification click handler
self.addEventListener('notificationclick', (event) => {
  event.notification.close();

  event.waitUntil(
    clients.matchAll({ type: 'window' })
      .then((clientList) => {
        // Check if already open
        for (let client of clientList) {
          if (client.url === '/' && 'focus' in client) {
            return client.focus();
          }
        }
        // Open new window
        if (clients.openWindow) {
          return clients.openWindow('/');
        }
      })
  );
});

console.log('✅ Service Worker Loaded Successfully');
