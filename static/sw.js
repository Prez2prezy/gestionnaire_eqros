/* ==================================================================
   sw.js — LE SERVICE WORKER DES RAPPELS (v7.12.0)
   Les Équipes du Rosaire — Diocèse de Grand-Bassam.
   Il vit silencieux dans le téléphone : quand une ronde de la chaîne
   (06h00 · 12h00 · 18h00 · 21h00) frappe, il montre la notification
   « 📿 Ta dizaine du jour t'attend » — même si l'application est
   fermée. Un tap sur la notification ouvre l'Espace de Prière.
   v7.13.11 — LE RACCOURCI PREND SA RETRAITE : la plateforme ne propose
   plus rien à installer. Le passeur reste silencieux à son poste pour
   ses vrais habitants : les rappels 🔔 des rondes, qui frappent même
   quand l'application est fermée.
   v7.23.0 — LE LIVRET HORS-LIGNE : le passeur GARDE DÉSORMAIS une page
   dans sa poche — /app/static/livret_dizaine.html, la dizaine qui prie
   sans internet ni base lointaine. Réseau d'abord (les mises à jour
   passent), cache en repli (hors ligne, le livret s'ouvre quand même).
   v7.24.0 — le livret vit AUSSI embarqué dans l'Espace de Prière
   (?embarque=1 — même page, même mémoire du téléphone, même cache).
   v7.24.2 — LA CACHE LAVÉE : la copie du 9 décembre était blessée (le
   double-encodage du versement — « DiocÃ¨se », « carrÃ©s »). La cache
   change de nom (livret-v7242) : à l'activation, l'ancienne copie
   blessée est jetée et le livret sain re-prend sa place — même sur les
   téléphones qui n'ont plus le réseau au réveil.
   v7.25.0 — LA CACHE AVANCE (livret-v7250) : le livret perd son badge
   « hors-ligne », son bouton « ◀ Page » et son geste inverse ; chaque
   grain porte son ✅ après 20 secondes. Les téléphones re-téléchargent
   la page neuve au premier passage en ligne.
   v7.25.1 — LA CACHE AVANCE ENCORE (livret-v7251) : le livret perd son
   bouton « Page ▶ » (le compteur reste, la page-grain tourne seule après
   son ✅) et ses boutons de mémoire (« Effacer ma mémoire », « toucher
   pour retirer ») — une journée priée est priée. Même mécanique : au
   premier passage en ligne, la copie neuve remplace l'ancienne.
   v7.25.2 — LA CACHE AVANCE ENCORE (livret-v7252) : « Page ▶ » revient
   SUR LE PC SEULEMENT (le téléphone garde son geste), il dort pendant
   les 20 secondes et s'allume quand le ✅ paraît ; le pont « 🔗 Remettre
   mes journées dans la chaîne » navigue le MÊME onglet, plus aucun
   nouvel onglet. Même mécanique : au premier passage en ligne, la copie
   neuve remplace l'ancienne.
   v7.25.3 — LA CACHE AVANCE ENCORE (livret-v7253) : la taille et la
   police du livret s'harmonisent à celles de la source (l'application) ;
   la dernière intention de chaque mystère porte les lignes vivantes de
   la chaîne (⛓️ Chaîne de la dernière séance → réserve) quand le livret
   vit dans l'Espace ; et le pont franchit le mur du cadre — la page
   suivante s'ouvre DANS LE MÊME ONGLET, une seule fois, plus jamais le
   double incrusté. Même mécanique : au premier passage en ligne, la
   copie neuve remplace l'ancienne.
   v7.25.4 — LA CACHE AVANCE ENCORE (livret-v7254) : le pont trouve la
   vraie porte — plus de page blanche après « 🔗 Remettre mes journées
   dans la chaîne » : le pont pose son ancre DANS le document de
   l'application et la clique, la navigation appartient alors à ce
   document lui-même — une seule navigation, l'adresse de la chaîne est
   toujours développée, plus jamais le coquillage vide. Même mécanique :
   au premier passage en ligne, la copie neuve remplace l'ancienne.
   v7.27.5 — LA CACHE AVANCE ENCORE (livret-v7275) : les pages du pocket
   sont SEULES — la couverture « 📿 Ta dizaine du jour » ne chevauche plus
   chaque page (quand la page-grain tournait seule, l'écran retombait sur
   la bannière et la prière restait en bas) ; la prière commence au som
   de la page tournée, le compteur ne compte plus de couverture, la
   sortie « ✖ Quitter » vit dans la barre du bas. Même mécanique : au
   premier passage en ligne, la copie neuve remplace l'ancienne.
   ================================================================== */
const ICONES = '/app/static/icon_espace_192.png';
const LIVRET = '/app/static/livret_dizaine.html';
const CACHE_LIVRET = 'livret-v7275';

self.addEventListener('install', (e) => {
  e.waitUntil(
    caches.open(CACHE_LIVRET)
      .then((c) => c.add(LIVRET).catch(() => { })));
  self.skipWaiting();
});

self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys()
      .then((cles) => Promise.all(
        cles.filter((c) => c.startsWith('livret-') && c !== CACHE_LIVRET)
            .map((c) => caches.delete(c))))
      .then(() => self.clients.claim()));
});

// Le reste file droit au réseau, rien n'est retenu, rien n'est modifié.
// (v7.23.0 — sauf le livret : répondu du cache quand le réseau dort.)
self.addEventListener('fetch', (e) => {
  let chemin = '';
  try { chemin = new URL(e.request.url).pathname; } catch (_) { return; }
  if (chemin !== LIVRET) return;
  e.respondWith(
    fetch(e.request)
      .then((r) => {
        const copie = r.clone();
        caches.open(CACHE_LIVRET)
          .then((c) => c.put(e.request, copie)).catch(() => { });
        return r;
      })
      .catch(() => caches.match(LIVRET)));
});

self.addEventListener('push', (e) => {
  let d = {};
  try { d = e.data.json(); } catch (_) {
    d = { titre: '📿 Les Équipes du Rosaire',
          corps: 'Ta dizaine du jour t\u2019attend.',
          lien: '/?espace=1' };
  }
  e.waitUntil(self.registration.showNotification(
    d.titre || '📿 Les Équipes du Rosaire', {
      body: d.corps || 'Ta dizaine du jour t\u2019attend.',
      icon: ICONES, badge: ICONES, tag: 'dizaine-du-jour',
      renotify: true, vibrate: [200, 100, 200],
      data: { lien: d.lien || '/?espace=1' }
    }));
});

self.addEventListener('notificationclick', (e) => {
  e.notification.close();
  const cible = (e.notification.data && e.notification.data.lien) || '/?espace=1';
  e.waitUntil(clients.matchAll({ type: 'window', includeUncontrolled: true })
    .then((liste) => {
      for (const fen of liste) {
        if ('focus' in fen) {
          try { fen.navigate(cible); } catch (_) { }
          return fen.focus();
        }
      }
      return clients.openWindow(cible);
    }));
});
