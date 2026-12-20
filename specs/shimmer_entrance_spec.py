"""Bluelium : entrée du nouvel onglet sur le fond Shimmer.

Planche « Animations et vibrations ». À chaque nouvel onglet :
- la page prend tout de suite la couleur de fond de Shimmer (pas de flash
  blanc avant le chargement) ;
- le fond Shimmer passe du flou au net en 0,9 s, puis une lueur le traverse ;
- le contenu (heure, champ, raccourcis) monte en cascade avec l'entrée de
  Shimmer, déjà présente.
Désactivé avec « Réduire les animations » et le mode d'effets « performance »
de Shimmer.
"""

CSS = 'third_party/shimmer/assets/index-Df-yEg5a.css'

NEW_FILES = {}

EDITS = [
    (
        CSS,
        '.corner.svelte-1n46o8q svg{width:18px;height:18px}\n',
        '.corner.svelte-1n46o8q svg{width:18px;height:18px}\n'
        '/* Bluelium : entrée du nouvel onglet */\n'
        'html{background:var(--bg-surface,#fbfcff)}\n'
        '@media (prefers-reduced-motion:no-preference){'
        ':root:not([data-fx=performance]) .bg-layer{animation:bluelium-bg-in .9s cubic-bezier(.2,.8,.2,1) .05s both}'
        ':root:not([data-fx=performance]) .bg-layer:after{content:"";position:absolute;inset:0;z-index:1;pointer-events:none;'
        'background:linear-gradient(105deg,transparent 35%,rgba(255,255,255,.16) 50%,transparent 65%);'
        'background-size:250% 100%;background-position:120% 0;animation:bluelium-sheen 1.3s ease-out .35s both}}\n'
        '@keyframes bluelium-bg-in{from{opacity:0;transform:scale(1.06);filter:blur(16px)}to{opacity:1;transform:none;filter:none}}\n'
        '@keyframes bluelium-sheen{from{background-position:120% 0}to{background-position:-30% 0}}\n',
    ),
]
