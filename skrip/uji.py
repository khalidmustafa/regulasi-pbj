"""Memeriksa hasil bangun: tautan dalam, kutipan, dan sisa data internal. python3 skrip/uji.py"""
import os, re, sys, json, html
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = A+'/public'; G = []
R = json.load(open(A+'/data/regulasi.json'))[1:]; PS = dict(json.load(open(A+'/data/pasal.json')))
for d, _, fs in os.walk(P):
    for f in fs:
        if not f.endswith('.html'): continue
        t = open(f'{d}/{f}', encoding='utf-8').read(); rel = os.path.relpath(f'{d}/{f}', P)
        for u in re.findall(r'(?:href|src|action)="([^"#]*)', t):
            u = html.unescape(u).split('?')[0]
            if not u or re.match(r'https?:|data:', u): continue
            x = P+u if u.startswith('/') else os.path.normpath(os.path.join(d, u))
            if os.path.isdir(x): x += '/index.html'
            if not os.path.isfile(x): G.append(f'{rel}: tautan putus {u}')
        if re.search(r'REG-\d{4}|dokumen-kerja|BELUM_DIVERIFIKASI|klasifikasi_akses', t): G.append(rel+': sisa data internal')
if len(R) < 250: G.append('jumlah regulasi turun drastis')
if len({r['id'] for r in R}) != len(R): G.append('ID ganda')
for r in R:
    f = f'{P}/{r["id"]}/index.html'
    if not os.path.isfile(f): G.append('tanpa halaman '+r['id']); continue
    if open(f, encoding='utf-8').read().count('<details') != len(PS.get(r['id'], [])): G.append('kutipan tidak cocok '+r['id'])
print('\n'.join(G[:40]) or f'Lulus: {len(R)} regulasi, tautan dalam utuh'); sys.exit(bool(G))
