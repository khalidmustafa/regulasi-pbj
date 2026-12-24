"""Membangun situs statis ke folder public/: python3 skrip/bangun.py [--pratinjau-pdf]"""
import os, sys, json, re, shutil, hashlib, datetime
from html import escape as e
from urllib.parse import urlsplit, quote
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = A+'/public'
baca = lambda f: json.load(open(f'{A}/{f}', encoding='utf-8'))
S = baca('isi/pengaturan.json'); T = baca('isi/tautan-tambahan.json'); PDF = baca('isi/pdf.json')
D = baca('data/regulasi.json'); META, R = D[0], D[1:]; PASAL = dict(baca('data/pasal.json'))
PDF_ON = S['pdf_tayang'] or '--pratinjau-pdf' in sys.argv
BY = {r['id']: r for r in R}; KEL = dict(META['kel']); BASE = S['alamat']; NAMA = S['nama']
BL = 'Januari Februari Maret April Mei Juni Juli Agustus September Oktober November Desember'.split()
for r in R: r['url'] = r['url'] or T.get(r['id'], '')
def tgl(s):
    m = re.fullmatch(r'(\d{4})-(\d\d)-(\d\d)', s or ''); return f'{int(m[3])} {BL[int(m[2])-1]} {m[1]}' if m else (s or '')
kls = lambda s: '' if s == 'Berlaku' else 'u' if re.search('^Berlaku|sebagian', s) else 'x'
ukuran = lambda b: f'{b/2**20:.1f}'.replace('.', ',')+' MB' if b >= 2**20 else f'{max(1, b//1024)} KB'
aset = {}
def tulis(f, s):
    os.makedirs(os.path.dirname(f'{P}/{f}') or P, exist_ok=True); open(f'{P}/{f}', 'w', encoding='utf-8').write(s)
def halaman(jalur, judul, desk, isi, naik, aktif='', kecil=True, cari=True, tambahan='', noindex=False):
    nav = ''.join(f'<a href="{naik}{h}"{" aria-current=page" if k == aktif else ""}>{l}</a>' for k, h, l in (('beranda','./' if not naik else '','Beranda'), ('daftar','daftar/','Semua regulasi'), ('tentang','tentang/','Tentang')))
    hero = f'''<div class="band{' kecil' if kecil else ''}" id="hero"><div class="w">{'' if kecil else '<h1>Cari regulasi pengadaan dan status berlakunya</h1>'}
<form id="f" role="search" action="{naik}daftar/"><input id="q" name="q" type="search" autocomplete="off" aria-label="Kata kunci" placeholder="Nomor, judul, atau kata kunci"><button>Cari</button></form>
<label class="cek"><input type="checkbox" id="isi" name="isi" value="1" form="f">Cari juga di isi pasal</label>{'' if kecil else f"""<div class="contoh">Contoh: <a href="daftar/?q=perpres+16+tahun+2018">perpres 16 tahun 2018</a><a href="daftar/?q=katalog+elektronik">katalog elektronik</a><a href="daftar/?q=jaminan+pelaksanaan&amp;isi=1">jaminan pelaksanaan (isi pasal)</a></div>"""}</div></div>''' if cari else ''
    kan = '' if noindex else f'<link rel="canonical" href="{BASE}/{jalur}">'
    return f'''<!DOCTYPE html><html lang="id"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(judul)}</title><meta name="description" content="{e(desk)}">{kan}{'<meta name="robots" content="noindex">' if noindex else ''}
<meta property="og:title" content="{e(judul)}"><meta property="og:description" content="{e(desk)}"><meta property="og:type" content="website"><meta property="og:url" content="{BASE}/{jalur}"><meta property="og:locale" content="id_ID"><meta property="og:site_name" content="{e(NAMA)}">
<link rel="icon" href="{naik or './'}aset/ikon.svg" type="image/svg+xml">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Schibsted+Grotesk:wght@600;700;800&family=Source+Sans+3:wght@400;600;700&display=swap">
<link rel="stylesheet" href="{naik or './'}aset/{aset['gaya.css']}">{tambahan}</head><body><a class="lompat" href="#m">Langsung ke isi</a>
<header><div class="w"><a class="merek" href="{naik or './'}">{e(NAMA)}</a><nav aria-label="Utama">{nav}</nav></div></header>
{hero}<main id="m">{isi}</main>
<footer><div class="w"><p><b>Bukan situs resmi pemerintah.</b> Dikelola <a href="https://kmp.co.id">KMP</a>. Bila ada perbedaan, yang berlaku adalah naskah resmi dari instansi penerbit.</p><p class="m">{len(R)} regulasi. Data per {tgl(META['tanggal'])}. <a href="{e(S['tautan_lapor'])}" rel="noopener">Laporkan kekeliruan</a></p></div></footer>
</body></html>'''
def baris(r, naik, ket=''):
    return f'<li class="r"><div class="k"><h3><a href="{naik}{r["id"]}/">{e(r["kode"])}</a></h3><span class="s {kls(r["s"])}">{e(r["s"])}</span></div><p>{e(r["tentang"])}</p>{ket}</li>'
def nama(x, tentang=True):
    a, i, t = x
    if not i: return e(t)
    return f'<a href="../{i}/">{e(BY[i]["kode"])}</a>'+(f' tentang {e(BY[i]["tentang"])}' if tentang else '')
def rinci(r):
    g = {}
    for x in r['riw']: g.setdefault(x[0], []).append(x)
    cab, ub, k = g.get('Dicabut dengan'), g.get('Diubah dengan'), kls(r['s'])
    aw = ''
    if k == 'x': aw = f'<div class="awas x">'+('<b>Sudah dicabut</b> dengan '+'; '.join(map(nama, cab))+'.' if cab else f'<b>{e(r["s"])}.</b> '+(e(r['cat']) or 'Disimpan sebagai arsip.'))+'</div>'
    elif k == 'u':
        b = []
        if ub: b.append('Baca bersama perubahannya: '+', '.join(nama(x, False) for x in ub)+'.')
        if cab: b.append('Dicabut dengan '+'; '.join(map(nama, cab))+'.')
        if r['cat']: b.append(e(r['cat']))
        aw = f'<div class="awas"><b>{e(r["s"])}.</b> '+(' '.join(b) or 'Rinciannya belum tercatat di pustaka ini. Periksa naskah resmi.')+'</div>'
    host = urlsplit(r['url']).netloc if r['url'] else ''
    berkas = PDF.get(r['id'], []) if PDF_ON else []
    aksi = ''
    if berkas: aksi += f'<a class="utama" href="{e(S["alamat_pdf"])}/{quote(berkas[0]["nama"])}">Buka PDF ({ukuran(berkas[0]["byte"])})</a><a href="{e(S["alamat_pdf"])}/{quote(berkas[0]["nama"])}?unduh=1">Unduh PDF</a>'
    if host: aksi += f'<a class="{"" if berkas else "utama"}" href="{e(r["url"])}" rel="noopener">Naskah di {e(host)}</a>'
    teks = f'{r["judul"]} ({r["s"]}) {BASE}/{r["id"]}/'
    aksi += f'<button id="salin" type="button" data-t="{e(r["judul"])}">Salin judul lengkap</button><a href="https://wa.me/?text={quote(teks)}" rel="noopener">Bagikan lewat WhatsApp</a>'
    data = [('Jenis', r['jenis']), ('Nomor', r['n']), ('Tahun', r['y']), ('Tentang', r['tentang']), ('Kelompok', KEL[r['kel']]), ('Berlaku sejak', tgl(r['mulai'])), ('Berlaku sampai', tgl(r['akhir'])), ('Status', r['s']), ('Status diperiksa', tgl(r['cek']))]
    dl = ''.join(f'<div><dt>{a}</dt><dd>'+(f'<span class="s {k}">{e(b)}</span>' if a == 'Status' else e(str(b)))+'</dd></div>' for a, b in data if b != '')
    pas = PASAL.get(r['id'], [])
    kut = (f'<p class="m">Pasal pilihan, bukan naskah lengkap.</p><input id="saring-pasal" type="search" placeholder="Saring pasal atau kata" aria-label="Saring kutipan pasal"><p id="nihil" hidden>Tidak ada kutipan yang cocok.</p>'
        + ''.join(f'<details id="{p[0].lower()}"{" open" if i == 0 else ""}><summary>{e(p[1])}</summary><p>{e(p[2])}</p></details>' for i, p in enumerate(pas))) if pas else '<p class="m">Belum ada kutipan pasal untuk regulasi ini.</p>'
    bk = f'<div class="blok"><h2>Berkas</h2><div class="berkas">'+''.join(f'<div><a href="{e(S["alamat_pdf"])}/{quote(b["nama"])}">{e(b["label"])}<span>PDF, {ukuran(b["byte"])}</span></a><a class="unduh" href="{e(S["alamat_pdf"])}/{quote(b["nama"])}?unduh=1" aria-label="Unduh {e(b["label"])}">Unduh</a></div>' for b in berkas)+'</div><p class="m" style="margin-top:8px">Salinan arsip KMP. Rujukan utama tetap naskah di instansi penerbit.</p></div>' if berkas else ''
    riw = ''.join(f'<h3>{e(a)}</h3><ul>'+''.join(f'<li>{nama(x)}</li>' for x in b)+'</ul>' for a, b in g.items()) or '<p class="m">Belum tercatat perubahan atau pencabutan.</p>'
    isi = f'''<div class="band jdl"><div class="w"><a href="../daftar/">Semua regulasi</a><p class="kode">{e(r['kode'])} <span class="s {k}">{e(r['s'])}</span></p><h1>{e(r['tentang'])}</h1><div class="aksi">{aksi}</div>{'' if host or berkas else '<p style="margin-top:12px">Tautan naskah resmi belum tercatat.</p>'}</div></div>
<section><div class="w">{aw}<div class="rinci"><div class="blok"><h2>Kutipan pasal{f" ({len(pas)})" if pas else ""}</h2>{kut}</div><aside>{bk}<div class="blok"><h2>Data regulasi</h2><dl>{dl}</dl></div><div class="blok riw"><h2>Riwayat</h2>{riw}</div></aside></div></div></section><script src="../aset/{aset['rinci.js']}"></script>'''
    ld = {'@context':'https://schema.org','@type':'Legislation','name':r['judul'],'legislationIdentifier':r['kode'],'legislationType':r['jenis'],'inLanguage':'id','url':f'{BASE}/{r["id"]}/','legislationLegalForce':'https://schema.org/'+('NotInForce' if k == 'x' else 'PartiallyInForce' if 'sebagian' in r['s'] else 'InForce')}
    if r['mulai']: ld['legislationDateVersion'] = r['mulai']
    if r['url']: ld['sameAs'] = r['url']
    desk = f'Status: {r["s"]}. {r["judul"]}. Riwayat perubahan'+(f', {len(pas)} kutipan pasal,' if pas else '')+' dan naskah resmi.'
    return halaman(r['id']+'/', f'{r["kode"]} tentang {r["tentang"]} | {NAMA}', desk[:300], isi, '../', tambahan='<script type="application/ld+json">'+json.dumps(ld, ensure_ascii=False).replace('<', '\\u003c')+'</script>')
def beranda():
    kel = ''.join(f'<a href="daftar/?kel={k}">{e(l)}<b>{sum(r["kel"] == k for r in R)}</b></a>' for k, l in META['kel'])
    inti = [BY[i] for i in ('perpres-16-2018','perpres-12-2021','perpres-46-2025','peraturan-lkpp-3-2026','peraturan-lkpp-2-2026','peraturan-lkpp-11-2021') if i in BY]
    baru = sorted((r for r in R if r['mulai']), key=lambda r: r['mulai'], reverse=True)[:6]
    isi = f'''<section><div class="w"><h2>Telusuri menurut kelompok</h2><div class="kel">{kel}</div></div></section><section><div class="w dua"><div><h2>Rujukan utama pengadaan pemerintah</h2><ul>{''.join(baris(r, '') for r in inti)}</ul></div><div><h2>Paling baru mulai berlaku</h2><ul>{''.join(baris(r, '', f'<p class="m">Berlaku sejak {tgl(r["mulai"])}</p>') for r in baru)}</ul></div></div></section>'''
    return halaman('', f'{NAMA}: cari peraturan dan status berlakunya', f'Pustaka {len(R)} regulasi pengadaan barang/jasa pemerintah, BUMN, BUMD, dan BLU beserta status hukum, riwayat perubahan, dan kutipan pasal.', isi, '', 'beranda', kecil=False)
def daftar():
    def op(id, judul, semua, arr): return f'<label>{judul}<select id="s-{id}"><option value="">{semua}</option>'+''.join(f'<option value="{e(str(v))}">{e(str(l))}</option>' for v, l in arr)+'</select></label>'
    u = lambda k, **a: [(x, x) for x in sorted({r[k] for r in R}, **a)]
    sar = op('kel','Kelompok','Semua kelompok',META['kel'])+op('jenis','Jenis','Semua jenis',u('jenis'))+op('y','Tahun','Semua tahun',u('y', reverse=True))+op('s','Status','Semua status',u('s'))
    urut = sorted(R, key=lambda r: (r['y'], r['mulai']), reverse=True)
    isi = f'<section><div class="w dft"><div class="sar">{sar}<button id="hapus" type="button">Hapus saringan</button></div><div><h2 id="jml" aria-live="polite">{len(R)} regulasi</h2><ul id="hasil">{"".join(baris(r, "../") for r in urut)}</ul><button id="lagi" type="button" hidden>Tampilkan lebih banyak</button></div></div></section><script src="../aset/{aset["daftar.js"]}"></script>'
    return halaman('daftar/', f'Semua regulasi | {NAMA}', f'Daftar {len(R)} regulasi pengadaan, dapat disaring menurut kelompok, jenis, tahun, dan status.', isi, '../', 'daftar')
def tentang():
    c = sum(not r['url'] for r in R)
    np = f'<li><b>Berkas PDF.</b> {len(PDF)} regulasi mempunyai salinan PDF dari arsip KMP. Salinan yang tidak lengkap atau hasil ketik ulang tidak ditampilkan.</li>' if PDF_ON else ''
    isi = f'''<section><div class="w t"><h1>Tentang pustaka ini</h1><p>Pustaka ini mengumpulkan regulasi yang dipakai dalam pengadaan barang/jasa di Indonesia: pemerintah, BUMN, BUMD, BLU, dan sektor terkait.</p><ul><li><b>Bukan sumber hukum.</b> Situs ini dikelola KMP, bukan situs resmi pemerintah. Bila ada perbedaan, yang berlaku adalah naskah resmi dari instansi penerbit.</li><li><b>Sumber data.</b> {len(R)} regulasi dan {f"{sum(map(len, PASAL.values())):,}".replace(",", ".")} kutipan pasal dari <a href="https://wiki.pengadaan.id">Wiki PBJ</a>, data per {tgl(META['tanggal'])}.</li><li><b>Status hukum.</b> Setiap regulasi mencantumkan tanggal terakhir statusnya diperiksa. Status dapat berubah sesudah tanggal itu.</li><li><b>Naskah resmi.</b> Tombol di halaman regulasi menuju situs instansi. {c} regulasi belum mempunyai tautan.</li>{np}<li><b>Kelompok.</b> Disusun menurut judul regulasi untuk memudahkan penelusuran.</li><li><b>Privasi.</b> Situs ini tidak memasang cookie dan tidak meminta pengunjung masuk.</li></ul></div></section>'''
    return halaman('tentang/', f'Tentang | {NAMA}', 'Sumber data, status hukum, dan batas pustaka regulasi pengadaan yang dikelola KMP.', isi, '../', 'tentang', cari=False)
shutil.rmtree(P, ignore_errors=True); os.makedirs(P+'/aset')
for f in os.listdir(A+'/aset'):
    b = open(f'{A}/aset/{f}', 'rb').read(); n, x = f.rsplit('.', 1)
    aset[f] = f if x == 'svg' else f'{n}.{hashlib.sha256(b).hexdigest()[:8]}.{x}'; open(f'{P}/aset/{aset[f]}', 'wb').write(b)
tulis('index.html', beranda()); tulis('daftar/index.html', daftar()); tulis('tentang/index.html', tentang())
for r in R: tulis(r['id']+'/index.html', rinci(r))
tulis('404.html', halaman('404', f'Halaman tidak ditemukan | {NAMA}', 'Halaman tidak ditemukan.', '<section><div class="w t"><h1>Halaman tidak ditemukan</h1><p>Periksa kembali alamatnya, atau cari regulasinya lewat kotak pencarian di atas.</p></div></section>', '/', noindex=True))
tulis('data/regulasi.json', json.dumps([{k: r[k] for k in ('id','kode','jenis','n','y','judul','tentang','s','mulai','kel')} for r in R], ensure_ascii=False, separators=(',', ':')))
shutil.copyfile(A+'/data/pasal.json', P+'/data/pasal.json')
tulis('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{BASE}/{u}</loc></url>' for u in ['', 'daftar/', 'tentang/']+[r['id']+'/' for r in R])+'</urlset>')
tulis('robots.txt', f'User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n'); tulis('CNAME', urlsplit(BASE).netloc+'\n'); tulis('.nojekyll', '')
print(len(R)+4, 'halaman; PDF', 'tampil' if PDF_ON else 'belum tampil')
