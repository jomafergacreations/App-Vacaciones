#!/usr/bin/env python3
"""Construye el vbaProject.bin del Excel de envío a partir de macro/ExcelEnvio.bas y lo mete en index.html (const VBA_ENVIO).

El formato sigue MS-OVBA y MS-CFB. No lleva código compilado: Excel lo compila al abrirlo.
Uso: python3 macro/generar_vba.py   (tras cambiar ExcelEnvio.bas)
"""
import base64, pathlib, re, struct
AQUI = pathlib.Path(__file__).resolve().parent
NADA = 0xFFFFFFFF

def comprimir(d):
    out = bytearray(b'\x01')
    for a in range(0, len(d), 4096):
        t = d[a:a+4096]; c = bytearray(); i = 0; visto = {}
        while i < len(t):
            pos = len(c); c.append(0); marca = 0
            for b in range(8):
                if i >= len(t): break
                bits = max(4, (i-1).bit_length()) if i else 4; mx = (0xFFFF >> bits) + 3; ml = mo = 0
                for j in reversed(visto.get(t[i:i+3], [])):
                    n = 3
                    while n < mx and i+n < len(t) and t[j+n] == t[i+n]: n += 1
                    if n > ml: ml, mo = n, i-j
                if ml >= 3:
                    c += struct.pack('<H', ((mo-1) << (16-bits)) | (ml-3)); marca |= 1 << b; paso = ml
                else: c.append(t[i]); paso = 1
                for k in range(i, i+paso):
                    if k+3 <= len(t): visto.setdefault(t[k:k+3], []).append(k)
                i += paso
            c[pos] = marca
        if len(c) > 4096: raise SystemExit('trozo que no comprime')
        out += struct.pack('<H', 0xB000 | (len(c)+2-3)) + c
    return bytes(out)

def cifrar(dato, semilla, clave):
    """Data Encryption de MS-OVBA 2.4.3.2 (CMG, DPB y GC: proyecto sin contraseña)"""
    o = [semilla, semilla ^ 2, semilla ^ clave]; u1, e1, e2 = clave, o[2], o[1]
    for p in [7] * ((semilla & 6)//2) + list(struct.pack('<I', len(dato))) + list(dato):
        e = p ^ ((e2 + u1) & 255); o.append(e); e2, e1, u1 = e1, e, p
    return bytes(o).hex().upper()

def cfb(raiz):
    """raiz: {nombre: bytes | {…}} → archivo compuesto v3 (sectores de 512)"""
    ent = [dict(n='Root Entry', t=5, c=1, l=NADA, r=NADA, k=NADA, d=b'')]
    def rama(hijos):
        ids = []
        for n in sorted(hijos, key=lambda x: (len(x), x.upper())):
            v = hijos[n]; e = dict(n=n, t=1 if isinstance(v, dict) else 2, c=1, l=NADA, r=NADA, k=NADA, d=b'' if isinstance(v, dict) else v)
            ent.append(e); i = len(ent)-1; ids.append(i)
            if isinstance(v, dict): e['k'] = rama(v)
        alto = len(ids).bit_length()
        def arbol(a, b, nivel):
            if a >= b: return NADA
            m = (a+b)//2; e = ent[ids[m]]; e['l'] = arbol(a, m, nivel+1); e['r'] = arbol(m+1, b, nivel+1)
            e['c'] = 0 if nivel == alto and nivel > 1 else 1   # la última fila, en rojo
            return ids[m]
        return arbol(0, len(ids), 1)
    ent[0]['k'] = rama(raiz)
    mini = b''; mfat = []; sect = []; fat = []
    def cadena(d):
        ini = len(sect); n = (len(d)+511)//512
        for i in range(n): sect.append(d[i*512:i*512+512].ljust(512, b'\0')); fat.append(ini+i+1 if i < n-1 else 0xFFFFFFFE)
        return ini
    for e in ent[1:]:
        e['z'] = len(e['d']); e['s'] = 0
        if e['t'] != 2: continue
        if e['z'] >= 4096: e['s'] = cadena(e['d']); continue
        ini = len(mfat); n = (e['z']+63)//64; e['s'] = ini
        for i in range(n): mfat.append(ini+i+1 if i < n-1 else 0xFFFFFFFE)
        mini += e['d'].ljust(n*64, b'\0')
    ent[0]['z'] = len(mini); ent[0]['s'] = cadena(mini)
    nm = (len(mfat)+127)//128; smf = cadena(b''.join(struct.pack('<I', x) for x in mfat).ljust(nm*512, b'\xff'))
    dirb = b''
    for e in ent:
        n = e['n'].encode('utf-16le') + b'\0\0'
        dirb += n.ljust(64, b'\0') + struct.pack('<HBBIII', len(n), e['t'], e['c'], e['l'], e['r'], e['k']) + b'\0'*36 + struct.pack('<IQ', e['s'], e['z'])
    vacio = b'\0'*68 + struct.pack('<III', NADA, NADA, NADA) + b'\0'*48
    while len(dirb) % 512: dirb += vacio
    sd = cadena(dirb); nf = 1
    while (len(fat)+nf) > nf*128: nf += 1
    sf = list(range(len(fat), len(fat)+nf)); fat += [0xFFFFFFFD]*nf; fat += [NADA]*(nf*128-len(fat))
    fb = b''.join(struct.pack('<I', x) for x in fat)
    cab = bytes.fromhex('D0CF11E0A1B11AE1') + b'\0'*16 + struct.pack('<HHHHH', 0x3E, 3, 0xFFFE, 9, 6) + b'\0'*6 + struct.pack('<IIIIIIIII', 0, nf, sd, 0, 4096, smf, nm, 0xFFFFFFFE, 0) + b''.join(struct.pack('<I', x) for x in sf + [NADA]*(109-nf))
    return cab + b''.join(sect) + fb

def proyecto(modulos):
    """modulos: [(nombre, 'doc' | 'mod', fuente)]"""
    r = lambda t, d=b'': struct.pack('<HI', t, len(d)) + d
    u = lambda s: s.encode('utf-16le')
    ref = rb'*\G{00020430-0000-0000-C000-000000000046}#2.0#0#C:\Windows\System32\stdole2.tlb#OLE Automation'
    d = r(1, struct.pack('<I', 3)) + r(2, struct.pack('<I', 0x409)) + r(0x14, struct.pack('<I', 0x409)) + r(3, struct.pack('<H', 1252)) + r(4, b'VBAProject') + r(5) + r(0x40) + r(6) + r(0x3D) + r(7, b'\0'*4) + r(8, b'\0'*4)
    d += struct.pack('<HIIH', 9, 4, 0x65BE0257, 6) + r(0xC) + r(0x3C)
    d += r(0x16, b'stdole') + r(0x3E, u('stdole')) + r(0xD, struct.pack('<I', len(ref)) + ref + b'\0'*6)
    d += r(0xF, struct.pack('<H', len(modulos))) + r(0x13, b'\xff\xff')
    vba = {'_VBA_PROJECT': bytes.fromhex('CC61FFFF000000')}
    for n, tipo, src in modulos:
        b = n.encode('cp1252'); d += r(0x19, b) + r(0x47, u(n)) + r(0x1A, b) + r(0x32, u(n)) + r(0x1C) + r(0x48) + r(0x31, b'\0'*4) + r(0x1E, b'\0'*4) + r(0x2C, b'\xff\xff') + r(0x22 if tipo == 'doc' else 0x21) + r(0x2B)
        vba[n] = comprimir(src)
    d += r(0x10); vba['dir'] = comprimir(d)
    p = ['ID="{7B0F6C52-3C0E-4C55-9A53-5D1F0E6A2C41}"'] + [(f'Document={n}/&H00000000' if t == 'doc' else f'Module={n}') for n, t, _ in modulos]
    p += ['Name="VBAProject"', 'HelpContextID="0"', 'VersionCompatible32="393222000"', f'CMG="{cifrar(bytes(4), 0x9A, 0xAC)}"', f'DPB="{cifrar(bytes(1), 0x34, 0xAC)}"', f'GC="{cifrar(bytes([255]), 0xCE, 0xAC)}"', '',
          '[Host Extender Info]', '&H00000001={3832D640-CF90-11CF-8E43-00A0C911005A};VBE;&H00000000', '', '[Workspace]'] + [f'{n}=0, 0, 0, 0, C' for n, _, _ in modulos] + ['']
    wm = b''.join(n.encode('cp1252') + b'\0' + u(n) + b'\0\0' for n, _, _ in modulos) + b'\0\0'
    return cfb({'VBA': vba, 'PROJECT': '\r\n'.join(p).encode('cp1252'), 'PROJECTwm': wm})

def doc(nombre, base):
    return '\r\n'.join([f'Attribute VB_Name = "{nombre}"', f'Attribute VB_Base = "0{{{base}-0000-0000-C000-000000000046}}"', 'Attribute VB_GlobalNameSpace = False', 'Attribute VB_Creatable = False',
        'Attribute VB_PredeclaredId = True', 'Attribute VB_Exposed = True', 'Attribute VB_TemplateDerived = False', 'Attribute VB_Customizable = True', '']).encode()

if __name__ == '__main__':
    b = proyecto([('ThisWorkbook', 'doc', doc('ThisWorkbook', '00020819')), ('Hoja1', 'doc', doc('Hoja1', '00020820')), ('Hoja2', 'doc', doc('Hoja2', '00020820')), ('Envio', 'mod', (AQUI/'ExcelEnvio.bas').read_bytes())])
    f = AQUI.parent/'index.html'; s = f.read_text(encoding='utf-8')
    s, n = re.subn(r"const VBA_ENVIO = '[^']*'", lambda m: f"const VBA_ENVIO = '{base64.b64encode(b).decode()}'", s)
    if n != 1: raise SystemExit('No encuentro VBA_ENVIO en index.html')
    f.write_text(s, encoding='utf-8'); print(f'VBA_ENVIO: {len(b)} bytes')
