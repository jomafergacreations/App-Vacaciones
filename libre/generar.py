"""Regenera libre/index.html (copia suelta para otros aeropuertos) a partir de index.html.
Uso: python3 libre/generar.py   ·   luego: python3 libre/generar.py --probar
Sin «Menzies», sin versión, novedades ni avisos de actualización, sin service worker ni manifiesto,
sin repositorio de sincronización por defecto y con claves propias (planning-libre-…) para no mezclarse
con la app principal, que vive en el mismo dominio. La primera base es «BASE · Mi aeropuerto» y usa
la clave de siempre de la copia suelta (planning-libre-v10), así que conserva los datos que ya tuviera."""
import os, re, sys, subprocess
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s = open(os.path.join(R, 'index.html'), encoding='utf-8').read()
viejo = open(os.path.join(R, 'libre', 'index.html'), encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    c = s.count(a)
    assert c == n if n else c > 0, f'{c}× «{a[:70]}»'
    s = s.replace(a, b)
# iconos dentro del HTML (se reutilizan los de la copia anterior)
ico = re.search(r'<link rel="icon"[^>]*href="data:[^"]+">', viejo).group(0)
apl = re.search(r'<link rel="apple-touch-icon" href="data:[^"]+">', viejo).group(0)
rep('<link rel="manifest" href="manifest.webmanifest">\n', '')
rep('<link rel="icon" type="image/png" sizes="32x32" href="favicon-32.png">', ico)
rep('<link rel="apple-touch-icon" href="apple-touch-icon.png">', apl)
# claves propias
rep('control-planning-v10', 'planning-libre-v10', 0)
rep("indexedDB.open('control-planning', 1)", "indexedDB.open('planning-libre', 1)")
rep("'cp-ui'", "'pl-ui'", 0); rep("'cp-carga'", "'pl-carga'", 0)
# sin Menzies ni AGP por defecto
rep('<small id="baseTxt">Menzies AGP</small>', '<small id="baseTxt"></small>')
rep('`Menzies ${', '`Base ${', 0)
rep("const BASE_DEF = () => ({ id:'agp', codigo:'AGP', nombre:'Málaga',", "const BASE_DEF = () => ({ id:'agp', codigo:'BASE', nombre:'Mi aeropuerto',")
rep("  if(b.id==='agp') return 'Málaga'; const n", "  const n")
# sin versión, novedades ni actualizaciones
rep('@media print{header.shell', '#verBtn,#novBtn,.ver,.verp{display:none!important}\n@media print{header.shell')
s = re.sub(r'\n    <button class="cabtn" id="novBtn".*', '', s, count=1)
s = re.sub(r'\n    <button class="ver" id="verBtn".*', '', s, count=1)
rep('const nueva = j.version && masNueva(j.version, APP_VERSION);', 'const nueva = false;   // copia suelta: sin versiones')
rep("${CARGA.version?` · versión ${esc(CARGA.version)}`:''}", '')
rep('  if(avisando || !/^https?:$/.test(location.protocol)) return;', '  return;   // copia suelta: no busca versiones nuevas')
rep("  if(!/^https?:$/.test(location.protocol)) return toast(`Tienes la versión ${APP_VERSION}`);", '  return;')
rep('function avisoActualizacion(v){', 'function avisoActualizacion(v){ return;   // copia suelta: nunca avisa de versiones')
rep('function puntoNovedades(){ ', 'function puntoNovedades(){ return; ')
rep('function abrirNovedades(){', 'function abrirNovedades(){ return;')
# sincronización sin repositorio por defecto, sin service worker
rep("SYNC.repo = SYNC.repo || 'jomafergacreations/control-planning-datos';", "SYNC.repo = SYNC.repo || '';")
rep('<input id="syncRepo" value="${esc(SYNC.repo)}" autocomplete', '<input id="syncRepo" value="${esc(SYNC.repo)}" placeholder="usuario/repositorio" autocomplete')
rep("if('serviceWorker' in navigator && location.protocol.startsWith('http')) navigator.serviceWorker.register('sw.js').catch(()=>{});", '/* copia suelta: sin service worker */')
assert 'Menzies' not in s and 'control-planning-v10' not in s
open(os.path.join(R, 'libre', 'index.html'), 'w', encoding='utf-8').write(s)
print('libre/index.html regenerada desde la', re.search(r"APP_VERSION = '([^']+)'", s).group(1))
if '--probar' in sys.argv:   # la prueba de humo con las claves de la copia suelta
    h = open(os.path.join(R, 'pruebas', 'humo.py'), encoding='utf-8').read()
    h = h.replace('control-planning-v10', 'planning-libre-v10').replace("os.path.dirname(os.path.dirname(os.path.abspath(__file__)))", repr(R))
    h = h.replace("if(lugaresBase(BASE)[0]!=='Alcazaba de Málaga') throw new Error('Bases: AGP no busca la Alcazaba'); ", "")
    open('/tmp/humo_libre.py', 'w', encoding='utf-8').write(h)
    sys.exit(subprocess.call([sys.executable, '/tmp/humo_libre.py', os.path.join(R, 'libre', 'index.html')], cwd=R))
