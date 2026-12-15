"""Prueba de humo de Control Planning: hay que pasarla ANTES de publicar cada versión.

Abre la app con datos inventados (nunca datos reales: este repositorio es público),
recorre todas las pantallas y diálogos, elige días y pone vacaciones en escritorio y móvil,
y falla si aparece cualquier error de JavaScript.

Uso:  python3 pruebas/humo.py [ruta/a/index.html]
Necesita Playwright para Python y Chrome (/usr/bin/google-chrome) o el Chromium de Playwright.
"""
import json, os, random, sys, datetime
from playwright.sync_api import sync_playwright

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, 'index.html'))
Y = datetime.date.today().year + (1 if datetime.date.today().month >= 10 else 0)
random.seed(7)

def rotacion(y, fd=False):
    n = (datetime.date(y, 12, 31) - datetime.date(y, 1, 1)).days + 1
    cod = []
    for i in range(n):
        d = datetime.date(y, 1, 1) + datetime.timedelta(days=i)
        r = random.random()
        cod.append('R' if d.weekday() >= 5 else 'F' if r < .02 else 'H' if r < .08 else 'X' if r < .09 else '')
    return ','.join(cod)

def datos():
    ts = []
    nombres = ['ALBA', 'BRUNO', 'CARLA', 'DIEGO', 'ELENA', 'FABIO', 'GLORIA', 'HUGO', 'IRIS', 'JAIME', 'LUCIA', 'MARIO']
    for i, nom in enumerate(nombres):
        fd = i in (2, 7)
        t = {'id': f'p{i}', 'nom': nom, 'ape': f'PRUEBA {chr(65+i)}', 'negocio': 'gh', 'depto': 'Pasaje',
             'contrato': 'discontinuo' if fd else ['completo', 'parcial'][i % 2],
             'modo': 'pct', 'valor': 100 if i % 2 == 0 else 60, 'grupo': f'Grupo {1 + i % 3}',
             'rol': 'sup' if i in (0, 5, 9) else '', 'rot': {str(Y): rotacion(Y, fd)},
             'horas': {}, 'bajas': [{'desde': f'{Y}-02-03', 'hasta': f'{Y}-02-10'}] if i == 4 else []}
        if i == 11:
            t['ciclo'] = {'v': 2, 'desde': f'{Y}-01-04', 't': [['06:00-14:00']*5 + ['R', 'R'], ['22:00-06:00']*2 + ['R', 'F', '14:00-20:00', '14:00-20:00', 'R'], ['R']*2 + ['09:00-17:00']*5]}
        if fd:
            t['cese'] = [{'desde': f'{Y}-01-01', 'hasta': f'{Y}-03-15'}, {'desde': f'{Y}-11-01', 'hasta': f'{Y}-12-14'}]
        ts.append(t)
    lunes = datetime.date(Y, 1, 4) - datetime.timedelta(days=datetime.date(Y, 1, 4).weekday())
    for s in range(8):
        for t in ts:
            t['horas'][str(lunes + datetime.timedelta(weeks=s))] = 30 + random.randint(0, 10)
    return {'trabajadores': ts, 'anio': Y,
            'cupos': {'gh|Pasaje': {'anios': {str(Y): {'dep': {'max': None, 'ag': 1, 'sup': 1, 'tramos': [{'desde': f'{Y}-07-01', 'hasta': f'{Y}-08-31', 'max': None, 'ag': 2, 'sup': 1}]},
                                                     'grupos': {'Grupo 1': {'max': 1, 'sup': None, 'tramos': []}}}}}}}

PASOS = [
    "ir('inicio')", "ir('personal')", "if(!document.querySelectorAll('.hub-c').length) throw new Error('Personal: al entrar deberían salir sus apartados')", "document.querySelector('.hub-c').click()", "if(!document.querySelector('.sub-cab') || document.querySelector('.hub-c')) throw new Error('Personal: al pulsar un apartado no se abre')", "ir('personal','alta')", "ir('personal','cal')", "if(!document.querySelector('.pcal-sel')) throw new Error('Personal › Calendario: falta elegir a quién')", "ir('personal','plan')", "if(!document.querySelector('.pl-cal')) throw new Error('Personal: falta el botón del calendario en cada fila')", "document.querySelector('.pl-cal').click()", "if(UI.perTab!=='cal' || !UI.perCal || !document.querySelector('#main .vnombre')) throw new Error('Personal: el botón del calendario no lo abre')", "abrirFicha(UI.perCal)", "verCalendario(UI.edit.id)", "if(UI.edit || UI.perTab!=='cal') throw new Error('Ficha: «Ver su calendario» no lo abre')", "ir('personal','bajas')", "ir('personal','plan')", "document.querySelector('.sub-vuelta').click()", "if(!document.querySelectorAll('.hub-c').length) throw new Error('Personal: al entrar deberían salir sus apartados')",
    "ir('jornada')", "if(!document.querySelectorAll('.hub-c').length) throw new Error('Jornada: al entrar deberían salir sus apartados')", "ir('jornada','control')", "ir('jornada','seg')", "ir('jornada','aj')", "if(!document.querySelector('.aj-sec')) throw new Error('Jornada: falta la tabla de ajustes')", "if(ajustesDe(S.trabajadores.find(t=>t.id==='p0'), S.anio)?.tocan==null) throw new Error('ajustesDe no calcula')", "if(!casosAJ(S.trabajadores, S.anio).length || !document.querySelector('.aj-casos')) throw new Error('Jornada: falta la tabla de AJ por grupo')", "descargarAJ()", "abrirJornada('p1')", "vaciarCapa()",
    "ir('vacaciones')", "if(!document.querySelectorAll('.hub-c').length) throw new Error('Vacaciones: al entrar deberían salir sus apartados')", "ir('vacaciones','res')", "UI.vacTab='dep';UI.vacZoom='mes';pintar()", "UI.vacZoom='tri';pintar()", "UI.vacZoom='anio';pintar()",
    "ir('inicio')", "if(!document.querySelector('.ini-hoy .ih-fecha') || document.querySelectorAll('.ia-b').length!==6 || document.querySelector('.ini-cab h2').textContent!=='Inicio') throw new Error('Inicio: falta la fecha de hoy o los accesos directos')", "document.querySelectorAll('.ia-b')[0].click()", "if(!document.querySelector('#capa .dlg')) throw new Error('Inicio: «Subir bajas» no abre el diálogo')", "vaciarCapa()", "ir('vacaciones','trab')", "if(UI.vacTrab || !document.querySelector('.it-intro')) throw new Error('Por trabajador: al entrar debería salir la introducción sin nadie elegido')", "if(document.querySelector('.it-p')) throw new Error('Por trabajador: la lista de personas no debe salir hasta elegir algo')", "UI.itSel={tipo:'grupo',val:'Grupo 1'};pintar();if(!document.querySelector('.it-p')) throw new Error('Por trabajador: al elegir un grupo no sale su gente')", "comboElige('p3')", "if(!document.querySelector('.vnombre')) throw new Error('Por trabajador: al elegir no sale su calendario')", "UI.vacTab='trab';UI.vacTrab='p2';pintar()", "if(!document.querySelector('.vd.cupo-si') || !document.querySelector('.vd.cupo-no')) throw new Error('Por trabajador: faltan los colores de cupo')", "UI.vacTab='dep';UI.vacZoom='mes';UI.vacMes=6;pintar();if(!document.querySelector('td.cupo-si')) throw new Error('Cuadrante: faltan los colores de cupo')", "(()=>{ const t=S.trabajadores.find(x=>x.id==='p1'), y=S.anio, ds=diasDelAnio(y).filter(d=>diaDe(t,d)==='T').slice(40,43); UI.vacTab='trab';UI.vacTrab='p1';pintar(); SEL={t:'p1',a:ds[0],b:ds[1],fin:true}; aplicarDia('AJ:tr'); SEL={t:'p1',a:ds[2],b:ds[2],fin:true}; aplicarDia('AJ:em'); const r=ajReparto(t,y); if(r.tr.length<2 || r.em.length<1) throw new Error('AJ: no apunta quién lo elige '+JSON.stringify(r)); pintar(); if(!document.querySelector('.vd.c-ajt') || !document.querySelector('.vd.c-aje')) throw new Error('AJ: el calendario no distingue trabajador y empresa'); if(!document.querySelector('.aj-tq') || !/elige la empresa/.test(document.querySelector('.vd.c-aje').title)) throw new Error('AJ: falta la descripción de quién lo elige'); SEL={t:'p1',a:ds[0],b:ds[0],fin:true}; aplicarDia('AJ:em'); if(t.ajq[ds[0]]!=='em') throw new Error('AJ: no cambia quién lo elige'); deshacerDia(); if(t.ajq[ds[0]]!=='tr') throw new Error('AJ: deshacer no devuelve quién lo elegía'); SEL={t:'p1',a:ds[0],b:ds[2],fin:true}; aplicarDia('T'); if(Object.keys(t.ajq).some(d=>ds.includes(d))) throw new Error('AJ: al quitar el AJ no se olvida quién lo elegía'); UI.vacTab='dep';UI.vacZoom='mes';UI.vacMes=Number(ds[0].slice(5,7))-1;SEL={t:'p1',a:ds[0],b:ds[0],fin:true}; aplicarDia('AJ:em'); pintar(); if(!document.querySelector('td.c-aje')) throw new Error('AJ: el cuadrante no distingue la empresa'); deshacerDia(); })()", "ir('jornada')", "UI.buscar='zzz';UI.vacQ='zzz';pintar()", "ir('vacaciones')", "if(UI.buscar||UI.vacQ) throw new Error('Al cambiar de módulo debería borrarse lo buscado')", "ir('calendario')", "if(document.querySelectorAll('.cal-mes').length!==12 || !document.querySelector('.cal-d.k-fest') || !document.querySelector('.cal-d.k-ss') || !document.querySelector('.cal-f')) throw new Error('Calendario: faltan los meses o los festivos')", "elegirDiaCal(S.anio+'-03-25')", "if(!document.querySelector('.cal-det') || !document.querySelector('.cal-d.sel')) throw new Error('Calendario: al pulsar un día no sale qué día es')", "ponerProv('Barcelona')", "if(!document.querySelector('.cal-d.k-fest')) throw new Error('Calendario: otra provincia sin festivos')", "ponerProv('Las Palmas')", "UI.calVer='lista';pintar()", "UI.calVer='meses';pintar()", "ponerProv('Málaga')", "elegirDiaCal(S.anio+'-03-25')", "cambiarAnio(1)", "cambiarAnio(-1)", "ir('puntos')", "if(!document.querySelectorAll('.hub-c').length) throw new Error('Puntos: al entrar deberían salir sus apartados')", "ir('puntos','lista')",
    "abrirFicha('p1')", "vaciarCapa()", "S.trabajadores.find(t=>t.id==='p0').ciclo=normCiclo({v:2,desde:lunesDe(S.anio+'-01-01'),t:[['06:00-14:00','06:00-14:00','06:00-14:00','06:00-14:00','06:00-14:00','R','R'],['22:00-06:00','22:00-06:00','R','F','14:00-20:00','14:00-20:00','R'],['R','R','09:00-17:00','09:00-17:00','09:00-17:00','09:00-17:00','R']]});abrirFicha('p0')", "if(!document.querySelector('.ciclo-tab')) throw new Error('Ficha: falta la rotación propia')", "semanaEnero(1)", "if(semCiclo(UI.edit.ciclo, S.anio+'-01-01')!==1) throw new Error('Rotación propia: la semana del 1 de enero no se cambia')", "semanaEnero(0)", "abrirMenuCiclo(0,5)", "if(!document.querySelector('#menuCiclo')) throw new Error('Rotación propia: no sale el menú del día')", "siguienteCiclo(1)", "siguienteCiclo(-1)", "abrirMenuCiclo(0,0)", "copiarDiaCiclo()", "abrirMenuCiclo(2,6)", "pegarDiaCiclo()", "if(UI.edit.ciclo.t[2][6]!==UI.edit.ciclo.t[0][0]) throw new Error('Rotación propia: no pega el día copiado')", "pegarDiaCiclo('22:00 a 06:00')", "if(UI.edit.ciclo.h[2][6]!==8) throw new Error('Rotación propia: no pega un horario escrito')", "pegarDiaCiclo('R')", "abrirMenuCiclo(1,3)", "ponerDiaCiclo(1,3,'F')", "ponerHorario(1,3,0,'08:00')", "ponerHorario(1,3,1,'14:00')", "if(UI.edit.ciclo.t[1][3]!=='F08:00-14:00' || UI.edit.ciclo.h[1][3]!==6) throw new Error('Rotación propia: el festivo no guarda su horario')", "copiarDiaCiclo()", "abrirMenuCiclo(2,6)", "pegarDiaCiclo()", "if(UI.edit.ciclo.t[2][6]!=='F08:00-14:00') throw new Error('Rotación propia: no pega un festivo con horario')", "pegarDiaCiclo('R')", "cerrarMenuCiclo()", "ponerDiaCiclo(0,5,'T')", "ponerHorario(0,5,0,'08:00')", "ponerHorario(0,5,1,'12:00')", "if(UI.edit.ciclo.h[0][5]!==4) throw new Error('Rotación propia: no calcula las horas del horario')", "ponerDiaCiclo(0,5,'R')", "ponerDiaCiclo(1,6,'F')", "cerrarMenuCiclo()", "if(UI.edit.contrato!=='completo') throw new Error('Rotación propia: no debe cambiar el contrato')", "if(!document.querySelector('.j-ciclo')) throw new Error('Rotación propia: no compara con su jornada')", "usarHorasCiclo()", "if(!(UI.edit.contrato==='completo' && UI.edit.reducido && Math.abs(UI.edit.red.valor-mediaCiclo(UI.edit.ciclo))<0.01)) throw new Error('Rotación propia: no pone la reducción')", "UI.edit.reducido=false;pintarFicha()", "aplicarCiclo()", "guardarFicha()", "if(S.trabajadores.find(t=>t.id==='p0').contrato!=='completo' || !ajustesDe(S.trabajadores.find(t=>t.id==='p0'), S.anio)?.propia || !anioCiclo(S.trabajadores.find(t=>t.id==='p0'), S.anio).horas) throw new Error('Rotación propia: no calcula su año o le cambia el contrato')", "abrirFicha('p2')", "vaciarCapa()", "abrirFicha()", "vaciarCapa()",
    "abrirCupos()", "cupAnio(1)", "cupAnio(-1)", "cupAmbito&&cupAmbito('Grupo 1')", "vaciarCapa()",
    "abrirPuntos()", "vaciarCapa()", "abrirDispo('p2')", "DISPO.solo=true;pintarDispo()", "DISPO.solo=false;pintarDispo()", "DISPO.amb='grp';pintarDispo()", "vaciarCapa()",
    "abrirDesprogs('p1')", "vaciarCapa()", "abrirCopias()", "vaciarCapa()", "abrirRotaciones()", "vaciarCapa()",
    "abrirImportar()", "vaciarCapa()", "abrirBajas()", "vaciarCapa()", "abrirPegar()", "vaciarCapa()",
    "abrirSeparar()", "vaciarCapa()", "abrirNovedades()", "vaciarCapa()", "abrirSync()", "vaciarCapa()",
    "S.trabajadores.forEach((t,i)=>{ if(i!==6) t.num=String(1000+i); });S.trabajadores[3].negocio='rb';UI.rsFuera=new Set();UI.rsDep='Pasaje';UI.rsDesde=S.anio+'-02-01';UI.rsHasta=S.anio+'-03-31';ir('rsms')",
    "if(!document.querySelector('.rs-pre') || !document.querySelector('.rs-alerta')) throw new Error('Subir a RSMS: falta la vista previa o el aviso de quien no tiene nº')",
    "(()=>{ const ls=rsmsLineas(); if(!ls.length) throw new Error('Subir a RSMS: no sale ninguna línea'); if(ls.some(l=>l.split(',').length!==9)) throw new Error('Subir a RSMS: líneas sin 9 campos'); if(ls.some(l=>l.startsWith('1006,'))) throw new Error('Subir a RSMS: sube a quien no tiene nº'); if(!ls.some(l=>l.startsWith('1003,'))) throw new Error('Subir a RSMS: falta el de otro producto'); if(ls.some(l=>l.startsWith('1004,') && /^0[3-9]\\/02|^10\\/02/.test(l.split(',')[2]))) throw new Error('Subir a RSMS: sube días de baja'); (()=>{ const fd=S.trabajadores.find(x=>x.id==='p2'); for(let d=S.anio+'-02-01'; d<=S.anio+'-03-15'; d=sumaDias(d,1)){ const c=codigoDia(fd,d), l=ls.find(x=>x.startsWith('1002,'+'') && x.includes(','+rsmsFechaTxt(d)+' ')); const deTrabajo = c==='' || c==='?' || COD_VAC.has(c) || !NO_TRABAJO.has(c); if(deTrabajo && (!l || l.split(',')[1]!=='9')) throw new Error('Subir a RSMS: la inactividad no va como 9 Furlough el '+d); if(c==='R' && (!l || l.split(',')[1]!=='10')) throw new Error('Subir a RSMS: en la inactividad no mantiene el descanso el '+d); if((c==='F'||c==='X') && (!l || l.split(',')[1]!=='9' || !festInactivos(fd, d, d).length)) throw new Error('Subir a RSMS: un festivo en la inactividad no va como Furlough ni se avisa el '+d); } })(); if(!ls.every(l=>l.endsWith(',PAX'))) throw new Error('Subir a RSMS: falta el departamento'); const tr=S.trabajadores[1]; const dF=diasDelAnio(S.anio).filter(d=>d>=S.anio+'-02-01'&&d<=S.anio+'-03-31').find(d=>diaDe(tr,d)==='F'); if(dF && !ls.includes(`1001,6,${rsmsFechaTxt(dF)} 00:01,23:59,F,,,,PAX`)) throw new Error('Subir a RSMS: el festivo no va como 6 con F'); const dH=diasDelAnio(S.anio).filter(d=>d>=S.anio+'-02-01'&&d<=S.anio+'-03-31').find(d=>diaDe(tr,d)==='H'); if(dH && !ls.includes(`1001,5,${rsmsFechaTxt(dH)} 00:01,23:59,,,,,PAX`)) throw new Error('Subir a RSMS: las vacaciones no van como 5'); const dT=diasDelAnio(S.anio).filter(d=>d>=S.anio+'-02-01'&&d<=S.anio+'-03-31').find(d=>diaDe(tr,d)==='T'); if(dT && ls.some(l=>l.startsWith('1001,') && l.includes(rsmsFechaTxt(dT)))) throw new Error('Subir a RSMS: sube días de trabajo'); })()",
    "rsmsPonerNum('p6','1006')", "if(document.querySelector('.rs-alerta:not(.rs-aviso)')) throw new Error('Subir a RSMS: el nº escrito no se guarda')",
    "rsmsMarca('p1',false)", "if(rsmsLineas().some(l=>l.startsWith('1001,'))) throw new Error('Subir a RSMS: no quita a quien se desmarca')", "rsmsTodos(true)",
    "rsmsTipo('R','')", "if(rsmsLineas().some(l=>l.split(',')[1]==='10')) throw new Error('Subir a RSMS: «No se sube» no quita los descansos')", "rsmsRestablecer()", "rsmsCodigo('H','vac')", "rsmsCodigo('H','')", "rsmsDepCod('Pasaje','PAX')",
    "UI.rsDesde=lunesDe(S.anio+'-01-14');UI.rsHasta=sumaDias(lunesDe(S.anio+'-01-14'),4);pintar();(()=>{ const p=rsmsDatos().ps.find(x=>x.t.id==='p2'); if(p.est!=='ok' || !p.cuenta.INA) throw new Error('Subir a RSMS: el fijo discontinuo inactivo no sube su Furlough'); })()", "rsmsTipo('INA','');(()=>{ const p=rsmsDatos().ps.find(x=>x.t.id==='p2'); if(p.est!=='nada' || !/No se sube/.test(p.motivo) || !document.querySelector('.rs-por')) throw new Error('Subir a RSMS: no dice por qué no sube el fijo discontinuo con la inactividad en «No se sube»'); })()", "rsmsRestablecer()",     "S.trabajadores.find(x=>x.id==='p7').rot[S.anio]=(()=>{ const a=S.trabajadores.find(x=>x.id==='p7').rot[S.anio].split(','); a[idxDia(S.anio+'-01-20')]='F'; return a.join(','); })();guardar();UI.rsDesde=S.anio+'-01-01';UI.rsHasta=S.anio+'-01-31';pintar()", "if(!document.querySelector('.rs-aviso') || !document.querySelector('.rs-fi')) throw new Error('Subir a RSMS: no avisa del festivo en la inactividad')", "ir('inicio')", "if(![...document.querySelectorAll('.tp')].some(x=>/festivos en su inactividad/.test(x.textContent))) throw new Error('Pendiente: no avisa del festivo en la inactividad')", "ir('rsms')",     "(()=>{ const ls=rsmsLineas(); if(!ls.some(l=>l.split(',')[1]==='10')) throw new Error('Subir a RSMS: los descansos no van como 10 Rest Day'); if(ls.some(l=>l.split(',')[1]==='6' && !l.split(',')[4])) throw new Error('Subir a RSMS: hay Day Off sin código (debería ser solo festivos y AJ)'); })()", "S.ajustes.rsms={eq:{R:{tipo:6,cod:''}},dep:{}};if(rsmsCfg().eq.R.tipo!==10) throw new Error('Subir a RSMS: no pasa el descanso antiguo a Rest Day')", "S.ajustes.rsms.eq.R={tipo:7,cod:''};if(rsmsCfg().eq.R.tipo!==7) throw new Error('Subir a RSMS: pisa un cambio del usuario')", "rsmsRestablecer()", "rsmsPlegarTodo(true)", "if(document.querySelector('.rs-pl[open]') || document.querySelectorAll('.rs-pl').length!==4) throw new Error('Subir a RSMS: no se pliegan los pasos')", "document.querySelector('.rs-pl[data-k=p4] .rs-bajar').click()", "if(document.querySelector('.rs-pl[data-k=p4]').open) throw new Error('Subir a RSMS: descargar con el paso plegado lo despliega')", "pintar();if(document.querySelector('.rs-pl[open]')) throw new Error('Subir a RSMS: no recuerda lo plegado')", "document.querySelector('.rs-pl[data-k=p3] summary').click()", "pintar();if(!document.querySelector('.rs-pl[data-k=p3]').open) throw new Error('Subir a RSMS: no recuerda lo desplegado')", "rsmsPlegarTodo(false)", "(()=>{ const ls=rsmsLineas(); const r=ls.find(l=>l.split(',')[1]==='10'), x=ls.find(l=>l.split(',')[4]==='X'), propias=new Set(S.trabajadores.filter(x=>x.ciclo).map(rsmsNum)), h=ls.find(l=>l.split(',')[1]==='5' && !propias.has(l.split(',')[0])); if(!r || !/ 14:00$/.test(r.split(',')[2]) || r.split(',')[3]!=='14:01') throw new Error('Subir a RSMS: el Rest Day no va de 14:00 a 14:01'); if(x && (!/ 08:00$/.test(x.split(',')[2]) || x.split(',')[3]!=='16:00')) throw new Error('Subir a RSMS: la X no va de 08:00 a 16:00'); if(h && (!/ 00:01$/.test(h.split(',')[2]) || h.split(',')[3]!=='23:59')) throw new Error('Subir a RSMS: las vacaciones no van de 00:01 a 23:59'); })()", "S.ajustes.rsms={v:2,eq:{R:{tipo:10,cod:''}},dep:{}};if(rsmsCfg().eq.R.ini!=='14:00' || rsmsCfg().eq.X.fin!=='16:00') throw new Error('Subir a RSMS: no pone los horarios a lo guardado de antes')", "rsmsRestablecer()", "rsmsHora('H','ini','07:00')", "if(!rsmsLineas().filter(l=>l.split(',')[1]==='5' && !new Set(S.trabajadores.filter(x=>x.ciclo).map(rsmsNum)).has(l.split(',')[0])).every(l=>/ 07:00$/.test(l.split(',')[2]))) throw new Error('Subir a RSMS: no cambia el horario')", "(()=>{ const casos={'8':'08:00','8:00':'08:00','0800':'08:00','1401':'14:01','7.30':'07:30','8h':'08:00','14:1':'14:01','24:00':null,'abc':null,'':null}; for(const [v,e] of Object.entries(casos)) if(leerHoraRs(v)!==e) throw new Error('Subir a RSMS: la hora '+JSON.stringify(v)+' da '+leerHoraRs(v)+' y debería dar '+e); if(document.querySelector('input[type=time].rs-h')) throw new Error('Subir a RSMS: sigue el selector de horas'); })()", "rsmsHora('H','ini','99:99')", "if(rsmsCfg().eq.H.ini!=='07:00') throw new Error('Subir a RSMS: acepta una hora mala')", "rsmsRestablecer()", "(()=>{ const t=S.trabajadores.find(x=>x.id==='p11'), num=rsmsNum(t); if(!num) throw new Error('Subir a RSMS: p11 sin nº'); UI.rsFuera=new Set(); UI.rsDesde=S.anio+'-02-01'; UI.rsHasta=S.anio+'-04-30'; const ls=rsmsLineas().filter(l=>l.startsWith(num+',')); const vc=d=>t.ciclo.t[semCiclo(t.ciclo,d)][diaSem(d)]; const vistos={T:0,R:0,F:0,H:0}; for(let d=UI.rsDesde; d<=UI.rsHasta; d=sumaDias(d,1)){ const r=codigoDia(t,d)||'', v=vc(d), l=ls.find(x=>x.split(',')[2].startsWith(rsmsFechaTxt(d)+' ')), c=l?l.split(','):[]; if(['X','AJ','PR','PNR'].includes(r)) continue; if(r==='H'){ if(v!=='R' && v[0]!=='F'){ const [a,b]=v.split('-'); if(c[1]!=='5' || c[2]!==rsmsFechaTxt(d)+' '+a || c[3]!==b) throw new Error('Subir a RSMS: la vacación de la rotación propia no lleva sus horas el '+d+': '+l); vistos.H++; } continue; } if(v==='R'){ if(c[1]!=='10') throw new Error('Subir a RSMS: el descanso de la rotación propia no va como Rest Day el '+d+': '+l); vistos.R++; } else if(v==='F'){ if(c[1]!=='6' || c[4]!=='F') throw new Error('Subir a RSMS: el festivo de la rotación propia no va como festivo el '+d+': '+l); vistos.F++; } else { const [a,b]=v.split('-'); if(c[1]!=='0' || c[2]!==rsmsFechaTxt(d)+' '+a || c[3]!==b) throw new Error('Subir a RSMS: el turno de la rotación propia no va con su horario el '+d+': '+l); vistos.T++; } } if(!vistos.T || !vistos.R || !vistos.F) throw new Error('Subir a RSMS: faltan casos de rotación propia '+JSON.stringify(vistos)); })()", "(()=>{ const f={contrato:'completo',bajas:[],rot:{},ciclo:normCiclo({v:2,desde:'2027-01-04',t:[['F06:00-14:00','R','08:00-15:00','T','','R','R']]})}, cfg=rsmsCfg(); const x=rsmsCiclo(f,'2027-01-04',cfg); if(JSON.stringify(x)!==JSON.stringify(['F','06:00','14:00'])) throw new Error('Subir a RSMS: el festivo con horas de la rotación propia da '+JSON.stringify(x)); f.rot={2027:Array(365).fill('').map((v,i)=>i===idxDia('2027-01-06')?'H':v).join(',')}; const y=rsmsCiclo(f,'2027-01-06',cfg); if(JSON.stringify(y)!==JSON.stringify(['H','08:00','15:00'])) throw new Error('Subir a RSMS: la vacación en día de turno da '+JSON.stringify(y)); f.contrato='discontinuo'; f.cese=[{desde:'2027-01-04',hasta:'2027-01-10'}]; if(rsmsCiclo(f,'2027-01-06',cfg)[0]!=='INA' || rsmsCiclo(f,'2027-01-05',cfg)[0]!=='R') throw new Error('Subir a RSMS: la inactividad con rotación propia no va bien'); f.cese=[]; if(!['sinHora','sinMarcar'].includes(rsmsCiclo(f,'2027-01-07',cfg).no) || rsmsCiclo(f,'2027-01-08',cfg).no!=='sinMarcar') throw new Error('Subir a RSMS: no detecta días sin horario'); f.bajas=[{desde:'2027-01-04',hasta:'2027-01-04'}]; if(rsmsCiclo(f,'2027-01-04',cfg).no!=='B') throw new Error('Subir a RSMS: sube una baja de rotación propia'); })()", "(()=>{ const t=S.trabajadores.find(x=>x.id==='p11'), num=rsmsNum(t); UI.rsDesde=(S.anio+1)+'-01-01'; UI.rsHasta=(S.anio+1)+'-01-31'; if(!rsmsLineas().some(l=>l.startsWith(num+',0,'))) throw new Error('Subir a RSMS: la rotación propia no se sube en un año sin rotación'); })()", "pintar()", "if(!document.querySelector('.rs-prop')) throw new Error('Subir a RSMS: no marca la rotación propia')", "rsmsAtajo('anio')", "rsmsAtajo('mes')", "UI.rsDep='Rampa';pintar()", "UI.rsDep='Pasaje';rsmsAtajo('sig')", "rsmsDescargar()",
    "abrirCtxMenu&&abrirCtxMenu()", "cerrarCtxMenu&&cerrarCtxMenu()", "cambiarTema()", "cambiarTema()", "cambiarTema()",
]

def elegir_y_poner(pg, t, vista):
    """Arrastra sobre tres días de trabajo de t, comprueba que sale el menú y pone vacaciones."""
    dd = pg.evaluate(f"(()=>{{const t=S.trabajadores.find(x=>x.id==='{t}');return diasDelAnio({Y}).filter(d=>admiteVac(t,d)).slice(60,63)}})()")
    m = int(dd[0][5:7]) - 1
    if vista == 'personal':
        pg.evaluate(f"S.anio={Y};verCalendario('{t}')"); pg.wait_for_timeout(400)
        if not pg.evaluate("UI.vista==='personal' && !!document.querySelector('#main .vd[data-t]')"):
            return f'Personal: no sale el calendario de {t}'
    else:
        pg.evaluate(f"S.anio={Y};UI.vacZoom='mes';UI.vacMes={m};ir('vacaciones','{vista}')")
        pg.wait_for_timeout(300)
        pg.evaluate(f"UI.vacTrab='{t}';pintar()"); pg.wait_for_timeout(200)
    a = pg.locator(f'[data-t="{t}"][data-d="{dd[0]}"]').first; b = pg.locator(f'[data-t="{t}"][data-d="{dd[-1]}"]').first
    a.scroll_into_view_if_needed(); b1 = a.bounding_box(); b2 = b.bounding_box()
    pg.mouse.move(b1['x'] + 4, b1['y'] + 4); pg.mouse.down(); pg.mouse.move(b2['x'] + 4, b2['y'] + 4, steps=4); pg.mouse.up()
    pg.wait_for_timeout(250)
    if not pg.evaluate("!!document.getElementById('menuDia') && !document.getElementById('menuDia').hidden"):
        return f'no sale el menú del día ({vista}, {t})'
    antes = pg.evaluate(f"vacEnRot(S.trabajadores.find(x=>x.id==='{t}'),{Y})")
    pg.evaluate("aplicarDia('H')"); pg.wait_for_timeout(200)
    despues = pg.evaluate(f"vacEnRot(S.trabajadores.find(x=>x.id==='{t}'),{Y})")
    if despues <= antes:
        return f'no se ponen las vacaciones ({vista}, {t}: {antes} → {despues})'
    pg.keyboard.press('Control+z'); pg.wait_for_timeout(150)
    if vista == 'personal' and pg.evaluate(f"vacEnRot(S.trabajadores.find(x=>x.id==='{t}'),{Y})") != antes:
        return f'Personal: Ctrl+Z no deshace en el calendario de {t}'
    return None

def main():
    fallos = []
    with sync_playwright() as p:
        chrome = '/usr/bin/google-chrome'
        b = p.chromium.launch(executable_path=chrome) if os.path.exists(chrome) else p.chromium.launch()
        for ancho in (1536, 390):
            pg = b.new_page(viewport={'width': ancho, 'height': 900})
            errores = []
            pg.on('pageerror', lambda e: errores.append(str(e)))
            pg.on('dialog', lambda d: d.accept())
            pg.add_init_script("localStorage.setItem('control-planning-v10', %s);localStorage.setItem('control-planning-v10-ctx','{\"negocio\":\"gh\",\"depto\":\"Pasaje\"}')" % json.dumps(json.dumps(datos())))
            pg.goto('file://' + INDEX); pg.wait_for_timeout(600)
            n = pg.evaluate("S.trabajadores.length")
            if n != 12 or pg.evaluate("FALLO_CARGA"):
                fallos.append(f'[{ancho}px] los datos de partida no se abren ({n} de 12 trabajadores): {pg.evaluate("FALLO_CARGA")}')
            if pg.evaluate("(()=>{ const t = S.trabajadores.find(t=>t.id==='p11'); return t ? horasCiclo(t, S.anio+'-01-05') : null; })()") != 8:
                fallos.append(f'[{ancho}px] la rotación propia guardada no se lee bien')
            for paso in PASOS:
                n = len(errores)
                try:
                    pg.evaluate(paso); pg.wait_for_timeout(120)
                except Exception as e:
                    errores.append(f'{e}'.split('\n')[0])
                if len(errores) > n:
                    fallos.append(f'[{ancho}px] {paso}: {errores[-1]}')
            if ancho > 1000:
                for vista in ('trab', 'dep', 'personal'):
                    for t in ('p1', 'p2', 'p0'):
                        n = len(errores)
                        try:
                            r = elegir_y_poner(pg, t, vista)
                        except Exception as e:
                            r = f'error al poner vacaciones ({vista}, {t}): {str(e).splitlines()[0]}'
                        if r: fallos.append(f'[{ancho}px] {r}')
                        if len(errores) > n: fallos.append(f'[{ancho}px] menú del día {vista} {t}: {errores[-1]}')
            pg.close()
    if fallos:
        print('FALLA la prueba de humo:'); [print(' -', f) for f in fallos]; sys.exit(1)
    print(f'Prueba de humo superada: {len(PASOS)} pasos × 2 anchos y vacaciones puestas en 9 casos (Cuadrante, Por trabajador y Personal), sin errores.')

if __name__ == '__main__':
    main()
