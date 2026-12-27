"""Menyusun data situs regulasi dari ekspor Wiki PBJ: python3 skrip/ambil_data.py <folder wiki-pbj>"""
import sys, re, json, glob, os, collections, yaml
W = sys.argv[1]; OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data')
JENIS = {'Permendikdasmen':'Peraturan Menteri Pendidikan Dasar dan Menengah','INSTRUKSI_MENTERI_PUPR':'Instruksi Menteri PUPR','INSTRUKSI_MENTERI_PU':'Instruksi Menteri PU','SURAT_MENTERI':'Surat Menteri','PEDOMAN_TATA_KERJA_SKK_MIGAS':'Pedoman Tata Kerja SKK Migas','KEPUTUSAN_MENTERI_KESEHATAN':'Keputusan Menteri Kesehatan','PERATURAN_BPKP':'Peraturan BPKP','PERATURAN_KPPU':'Peraturan KPPU','PERATURAN_MA':'Peraturan Mahkamah Agung','PERMENKES':'Peraturan Menteri Kesehatan','PERMENAKER':'Peraturan Menteri Ketenagakerjaan','PMK':'Peraturan Menteri Keuangan','PP':'Peraturan Pemerintah','UU':'Undang-Undang','Perpres':'Peraturan Presiden','Keppres':'Keputusan Presiden','INPRES':'Instruksi Presiden','PERATURAN_OJK':'Peraturan OJK','KEPUTUSAN_MENTERI_PUPR':'Keputusan Menteri PUPR','PERBUP':'Peraturan Bupati','PERATURAN_KEPALA_DAERAH':'Peraturan Gubernur','Perpol':'Peraturan Kepolisian','Permendagri':'Peraturan Menteri Dalam Negeri','KUHPerdata':'KUH Perdata'}
PENDEK = {'INSTRUKSI_MENTERI_PUPR':'Instruksi Menteri PUPR','INSTRUKSI_MENTERI_PU':'Instruksi Menteri PU','SURAT_MENTERI':'Surat Menteri','PEDOMAN_TATA_KERJA_SKK_MIGAS':'Pedoman SKK Migas','KEPUTUSAN_MENTERI_KESEHATAN':'Kepmenkes','PERATURAN_BPKP':'Peraturan BPKP','PERATURAN_KPPU':'Peraturan KPPU','PERATURAN_MA':'Perma','PERMENKES':'Permenkes','PERMENAKER':'Permenaker','INPRES':'Inpres','PERATURAN_OJK':'POJK','KEPUTUSAN_MENTERI_PUPR':'Kepmen PUPR','PERBUP':'Perbup','PERATURAN_KEPALA_DAERAH':'Pergub','Peraturan LKPP':'Peraturan LKPP'}
# Kelompok diturunkan dari judul; urutan menentukan prioritas.
KEL = [
 ('bumn','BUMN, BUMD, dan BLU',r'badan usaha milik|badan layanan umum|\bBLUD?\b'),
 ('konstruksi','Jasa konstruksi',r'konstruksi|bangunan gedung|aspal|keinsinyuran|standar harga satuan tertinggi'),
 ('pbj','Pengadaan barang/jasa',r'pengadaan (barang|minyak)|katalog|e-purchasing|swakelola|pengelola pengadaan|pasar digital|lkpp|belanja barang/jasa|pembelian barang'),
 ('pajak','Perpajakan',r'pajak|perpajakan|meterai'),
 ('pegawai','Aparatur dan kelembagaan',r'pegawai|aparatur|perangkat daerah|penjabat|karier|pelaksana harian|kecamatan|akuntabilitas kinerja'),
 ('keuangan','Keuangan negara dan daerah',r'keuangan negara|keuangan daerah|keuangan badan|pengelolaan keuangan|perbendaharaan|anggaran|belanja|pembayaran|standar biaya|harga satuan regional|barang milik|perjalanan dinas|kontrak tahun jamak|penerimaan negara|alokasi khusus|surat berharga|bantuan pemerintah|bantuan operasional|pemeriksa|hubungan keuangan|kuasa pengguna anggaran|pejabat pembuat komitmen|ganti kerugian|pengendalian intern'),
 ('hukum','Hukum dan penegakan',r'pidana|korupsi|peradilan|mahkamah|administrasi pemerintahan|perdata|persaingan|monopoli|pembentukan peraturan|kolusi|informasi'),
 ('usaha','Usaha, perizinan, dan tenaga kerja',r'usaha|perseroan|badan hukum|koperasi|perizinan|penanaman modal|perdagangan|tingkat komponen|pengupahan|ketenagakerjaan|keselamatan dan kesehatan|jaminan sosial|pemilik manfaat|cipta kerja|penjaminan'),
 ('infra','Infrastruktur, energi, dan lahan',r'infrastruktur|pengadaan tanah|energi|listrik|minyak|pertambangan'),
]
URUT = ['pbj','konstruksi','bumn','keuangan','pajak','usaha','infra','pegawai','hukum','lain']
def baca(f):
    m = re.match(r'---\n(.*?)\n---\n(.*)', open(f, encoding='utf-8').read(), re.S)
    return yaml.safe_load(m[1]), m[2]
def polos(s): return re.sub(r'\\([][().*_#>~`-])', r'\1', re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', s)).replace('**','').strip()
R, K = [], {}
for f in sorted(glob.glob(W+'/konten/regulasi/*.md')):
    id = os.path.basename(f)[:-3]
    if id == 'index': continue
    d, b = baca(f)
    g = lambda k: (re.search(r'^- \*\*'+re.escape(k)+r':\*\* (.*)$', b, re.M) or ['',''])[1].strip()
    judul = ' '.join(d['title'].split()); j, n, y = g('Jenis'), g('Nomor'), g('Tahun')
    tentang = judul.split(' tentang ', 1)[1] if ' tentang ' in judul else judul
    if j == 'LAINNYA': j = judul.split(' Nomor ', 1)[0]
    p = PENDEK.get(j, j)
    kode = 'KUH Perdata' if j == 'KUHPerdata' else f'{p} {n}' + ('' if re.search(r'/'+y+r'(/|$)', n) else f'/{y}')
    tanpa_nomor = not n and j != 'KUHPerdata'  # panduan dan syarat layanan LKPP yang terbit tanpa nomor
    if tanpa_nomor: j, kode = 'Panduan dan ketentuan layanan LKPP', judul.split(' (', 1)[0]
    riw = []
    for a, isi in re.findall(r'^\*\*([^*\n]+):\*\*\n\n((?:- .*\n?)+)', b.split('## Linimasa')[0], re.M):
        for x in re.findall(r'^- (.*)$', isi, re.M):
            t = re.search(r'regulasi/([^)]+)\.md', x); riw.append([a, t[1] if t else '', polos(x)])
    catatan = polos((re.search(r'^> (.*)$', b, re.M) or ['',''])[1])
    catatan = re.sub(r'^(Status hukum: [^.]*\.|Tidak berlaku lagi\.)\s*', '', catatan)
    catatan = re.sub(r'Diperiksa (?:terhadap sumber resmi )?per [\d-]+\.\s*|Halaman ini disimpan sebagai arsip sejarah regulasi\.', '', catatan).strip()
    kel = next((k for k,_,r in KEL if re.search(r, tentang, re.I)), 'lain')
    if j == 'KUHPerdata': kel = 'hukum'
    if tanpa_nomor: kel = 'pbj'
    u = re.findall(r'https?://[^>\s)]+', g('Naskah resmi'))
    r = dict(id=id, kode=kode, jenis=JENIS.get(j, j), n=n, y=int(y), judul=judul, tentang=tentang, s=d['status_hukum'], cek=str(d['tanggal_cek']), mulai=g('Berlaku sejak'), akhir=g('Berlaku sampai'), url=u[0] if u else '', kel=kel, riw=riw, cat=catatan, nk=0)
    pas = []
    for lab, kid in re.findall(r'^- \[([^\]]+)\]\(\.\./kutipan/(KUT-\d+)\.md\)', b, re.M):
        _, kb = baca(f'{W}/konten/kutipan/{kid}.md')
        isi = kb.split('Kutipan verbatim', 1)[-1]
        q = '\n'.join(l[1:].strip() for l in isi.splitlines() if l.startswith('>'))
        pas.append([kid, lab, re.sub(r'\n{2,}', '\n', polos(q)).strip()])
    kunci = lambda p: [int(x) for x in re.findall(r'\d+', p[1])][:4]
    pas.sort(key=lambda p: (0 if p[1].startswith('Pasal') else 1, kunci(p), p[1]))
    if pas: K[id] = pas; r['nk'] = len(pas)
    R.append(r)
ids = {r['id'] for r in R}
meta = dict(tanggal=json.load(open(W+'/ekspor.json'))['tanggal'], kel=[[k, dict([(a, b) for a,b,_ in KEL]+[('lain','Lainnya')])[k]] for k in URUT])
os.makedirs(OUT, exist_ok=True)
def tulis(nm, arr): open(f'{OUT}/{nm}','w',encoding='utf-8').write('[\n'+',\n'.join(json.dumps(x, ensure_ascii=False) for x in arr)+'\n]\n')
tulis('regulasi.json', [meta]+R); tulis('pasal.json', [[k, v] for k, v in K.items()])
if __name__ == '__main__':
    print(len(R), 'regulasi;', sum(r['nk'] for r in R), 'kutipan; tautan resmi', sum(bool(r['url']) for r in R))
