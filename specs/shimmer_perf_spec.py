"""Bluelium : réduction de la charge GPU de Shimmer Tabs (macOS / tous OS).

Causes corrigées sans changer le rendu :
1. Le fond WebGL2 par défaut (`ou()`) tournait sans limite à 60/120 Hz même
   au repos et même onglet masqué (`document.hidden`), forçant aussi le
   re-floutage `backdrop-filter` de toutes les tuiles à chaque frame :
   - `powerPreference: 'low-power'` ;
   - pause complète quand `document.hidden` (`visibilitychange`) ;
   - cadence d'entretien 24 ips (fenêtre active) / 10 ips (fenêtre inactive)
     hors intro et mise en avant (où la cadence native est conservée).
2. Le `MutationObserver` sur `document.documentElement` relisait 12 propriétés
   CSS (`getComputedStyle`) et lançait un rendu WebGL supplémentaire à chaque
   mutation d'attribut, y compris les déplacements de souris (`pointermove`) :
   il vérifie désormais si les jetons `--shimmer-*` / attributs de thème ont
   réellement changé.
3. `no()` (`pointermove`) écrivait `--px`/`--py` (inutilisés) et `--mx`/`--my`
   sur `<html>` à chaque frame, invalidant les styles de tout le document :
   suppression de `--px`/`--py`, limitation à 30 ips et arrêt hors fond à
   parallaxe (`eo <= 0`).
4. Le moteur ciel/nuages (`dist-Cnb2SC3a.js`) saute le dessin quand l'onglet
   est masqué (`document.hidden`).
5. Promotion GPU (`will-change: transform`) sur les pseudo-éléments animés du
   fond étoiles et `contain: strict` sur le canvas Shimmer.

S'applique après shimmer-search.
"""

JS = 'third_party/shimmer/assets/index-DwBHeBUD.js'
DIST = 'third_party/shimmer/assets/dist-Cnb2SC3a.js'
CSS = 'third_party/shimmer/assets/index-Df-yEg5a.css'

NEW_FILES = {}

EDITS = [
    # 1. Contexte WebGL2 Shimmer en mode basse consommation (low-power).
    (
        JS,
        'new ic({canvas:e,width:t.width,height:t.height,dpr:t.dpr,alpha:!0,'
        'antialias:!1,autoClear:!1,depth:!1,premultipliedAlpha:!0,'
        'preserveDrawingBuffer:!1,stencil:!1,webgl:2})',
        'new ic({canvas:e,width:t.width,height:t.height,dpr:t.dpr,alpha:!0,'
        'antialias:!1,autoClear:!1,depth:!1,premultipliedAlpha:!0,'
        'preserveDrawingBuffer:!1,stencil:!1,powerPreference:`low-power`,webgl:2})'
        '/* Bluelium : GPU basse conso */',
    ),
    # 2. Boucle WebGL2 : pause si caché, 24 ips au repos (10 ips hors focus),
    #    cadence native pendant intro/emphasize, et MutationObserver filtré.
    (
        JS,
        'C=e=>{c=null,v(e),w()},'
        'w=()=>{c===null&&!s.matches&&h&&(c=requestAnimationFrame(C))},'
        'T=()=>{m=null,w()};'
        'x(),t.intro!==!1&&y(),v(performance.now()),'
        'requestAnimationFrame(()=>{F(a,!0)}),r=b;'
        'let E=new ResizeObserver(S);E.observe(n);'
        'let D=()=>{g(),l=requestAnimationFrame(t=>{e.readColors(),v(t)})},'
        'ee=new IntersectionObserver(([e])=>{h=e?.isIntersecting??!0,h?T():_()});'
        'ee.observe(n);'
        'let te=new MutationObserver(D);'
        'te.observe(document.documentElement,{attributes:!0});'
        'let O=()=>{s.matches?(u=null,d=null,_(),v(performance.now())):T()};'
        'return o.addEventListener(`change`,D),s.addEventListener(`change`,O),O(),'
        '()=>{r===b&&(r=null),F(a,!1),_(),g(),E.disconnect(),ee.disconnect(),'
        'te.disconnect(),o.removeEventListener(`change`,D),'
        's.removeEventListener(`change`,O),e.dispose()}',
        '_blL=0,_blH=!document.hidden,'
        'C=e=>{c=null;if(!_blH)return;'
        'let _blQ=u||d?0:document.hasFocus()?42:100;'
        'if(_blQ===0||e-_blL>=_blQ)_blL=e,v(e);w()},'
        'w=()=>{c===null&&!s.matches&&h&&_blH&&(c=requestAnimationFrame(C))},'
        'T=()=>{m=null,_blL=0,w()},'
        '_blV=()=>{_blH=!document.hidden,_blH&&h?T():_()};'
        'x(),t.intro!==!1&&y(),v(performance.now()),'
        'requestAnimationFrame(()=>{F(a,!0)}),r=b;'
        'let E=new ResizeObserver(S);E.observe(n);'
        'let _blK=``,_blG=()=>{let r=document.documentElement,cs=getComputedStyle(n);'
        'return `${r.getAttribute(`data-light`)}|${r.getAttribute(`data-fx`)}|`'
        '+`${cs.getPropertyValue(`--shimmer-start`)}|`'
        '+`${cs.getPropertyValue(`--shimmer-highlight`)}`},'
        'D=()=>{_blK=_blG(),g(),l=requestAnimationFrame(t=>{e.readColors(),v(t)})},'
        '_blDm=()=>{let k=_blG();k!==_blK&&(_blK=k,g(),l=requestAnimationFrame(t=>{e.readColors(),v(t)}))},'
        'ee=new IntersectionObserver(([e])=>{h=e?.isIntersecting??!0,h&&_blH?T():_()});'
        'ee.observe(n);'
        'let te=new MutationObserver(_blDm);'
        'te.observe(document.documentElement,{attributes:!0,'
        'attributeFilter:[`class`,`style`,`data-light`,`data-fx`,`data-picture`]});'
        'let O=()=>{s.matches?(u=null,d=null,_(),v(performance.now())):T()};'
        'return _blK=_blG(),o.addEventListener(`change`,D),s.addEventListener(`change`,O),'
        'document.addEventListener(`visibilitychange`,_blV),O(),'
        '()=>{r===b&&(r=null),F(a,!1),_(),g(),E.disconnect(),ee.disconnect(),'
        'te.disconnect(),o.removeEventListener(`change`,D),'
        's.removeEventListener(`change`,O),'
        'document.removeEventListener(`visibilitychange`,_blV),e.dispose()}'
        '/* Bluelium : cadence adaptative */',
    ),
    # 3. pointermove : ne plus écrire --px/--py (inutilisés), limiter à 30 ips
    #    et ignorer si aucun fond parallaxe n'est monté (eo <= 0).
    (
        JS,
        'function no(){Za+=(Ya-Za)*.08,Qa+=(Xa-Qa)*.08,'
        'Ka.style.setProperty(`--px`,`${Za.toFixed(1)}px`),'
        'Ka.style.setProperty(`--py`,`${Qa.toFixed(1)}px`),'
        'Ka.style.setProperty(`--mx`,(Za/innerWidth*2-1).toFixed(4)),'
        'Ka.style.setProperty(`--my`,(Qa/innerHeight*2-1).toFixed(4)),'
        '$a=Math.abs(Ya-Za)+Math.abs(Xa-Qa)>.3?requestAnimationFrame(no):0}',
        'var blueliumPtrAt=0;'
        'function no(t){if(eo<=0){$a=0;return}'
        'if(t&&t-blueliumPtrAt<33){$a=requestAnimationFrame(no);return}'
        'blueliumPtrAt=t||0,Za+=(Ya-Za)*.14,Qa+=(Xa-Qa)*.14,'
        'Ka.style.setProperty(`--mx`,(Za/innerWidth*2-1).toFixed(4)),'
        'Ka.style.setProperty(`--my`,(Qa/innerHeight*2-1).toFixed(4)),'
        '$a=Math.abs(Ya-Za)+Math.abs(Xa-Qa)>.3?requestAnimationFrame(no):0}'
        '/* Bluelium : parallaxe limitée */',
    ),
    # 4. Fond ciel/nuages : ne pas dessiner lorsque l'onglet est caché.
    (
        DIST,
        'let t=e=>{this.raf=requestAnimationFrame(t);'
        'let n=1e3/(this.opts.fps??30),r=e-this.lastDraw;'
        'r<n||(this.lastDraw=e-r%n,this.draw(e))};',
        'let t=e=>{this.raf=requestAnimationFrame(t);'
        'if(document.hidden)return;'
        'let n=1e3/(this.opts.fps??30),r=e-this.lastDraw;'
        'r<n||(this.lastDraw=e-r%n,this.draw(e))};/* Bluelium */',
    ),
    # 5. Promotion GPU sur les couches d'étoiles en dérive continue et isolation
    #    du canvas Shimmer.
    (
        CSS,
        'animation:svelte-1p75bi0-drift calc(20s * var(--motion,1)) linear infinite;'
        'background-size:350px 350px;position:absolute;inset:0 -350px 0 0}',
        'animation:svelte-1p75bi0-drift calc(20s * var(--motion,1)) linear infinite;'
        'background-size:350px 350px;will-change:transform;position:absolute;'
        'inset:0 -350px 0 0}',
    ),
    (
        CSS,
        'animation:svelte-1p75bi0-drift-near calc(34s * var(--motion,1)) linear infinite;'
        'background-size:600px 560px;position:absolute;inset:0 -600px 0 0}',
        'animation:svelte-1p75bi0-drift-near calc(34s * var(--motion,1)) linear infinite;'
        'background-size:600px 560px;will-change:transform;position:absolute;'
        'inset:0 -600px 0 0}',
    ),
    (
        CSS,
        'canvas.svelte-2fwgtd{--shimmer-alpha:.35;',
        'canvas.svelte-2fwgtd{contain:strict;--shimmer-alpha:.35;',
    ),
]
