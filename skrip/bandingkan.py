"""Merangkum perubahan data: python3 skrip/bandingkan.py <data lama> <data baru> <keluaran.md>
Keluaran kosong bila tidak ada regulasi atau kutipan yang berubah (tanggal ekspor saja tidak dihitung)."""
import sys, json
def baca(d):
    r = json.load(open(d+'/regulasi.json', encoding='utf-8'))[1:]
    return {x['id']: x for x in r}, dict(json.load(open(d+'/pasal.json', encoding='utf-8')))
(L, PL), (B, PB) = baca(sys.argv[1]), baca(sys.argv[2])
LABEL = {'s':'status', 'judul':'judul', 'url':'tautan resmi', 'riw':'riwayat', 'mulai':'tanggal berlaku', 'akhir':'tanggal berakhir', 'cat':'catatan status', 'cek':'tanggal pemeriksaan', 'kel':'kelompok'}
o = [f'- **Baru:** {B[i]["judul"]} ({B[i]["s"]})' for i in B if i not in L]
o += [f'- **Hilang dari wiki, mohon diperiksa:** {L[i]["judul"]}' for i in L if i not in B]
for i in B:
    if i not in L: continue
    u = []
    if L[i]['s'] != B[i]['s']: u.append(f'status {L[i]["s"]} menjadi **{B[i]["s"]}**')
    u += [n for k, n in LABEL.items() if k != 's' and L[i][k] != B[i][k]]
    if PL.get(i) != PB.get(i): u.append(f'kutipan pasal ({len(PL.get(i, []))} menjadi {len(PB.get(i, []))})')
    if not u and {k: v for k, v in L[i].items() if k != 'nk'} != {k: v for k, v in B[i].items() if k != 'nk'}: u.append('data lain')
    if u: o.append(f'- {B[i]["kode"]}: '+', '.join(u))
with open(sys.argv[3], 'w', encoding='utf-8') as f:
    if o: f.write('Perubahan dari Wiki PBJ. Setujui (merge) untuk menayangkannya.\n\n'+'\n'.join(o[:200])+(f'\n\nDan {len(o)-200} perubahan lain.' if len(o) > 200 else '')+'\n')
print(len(o), 'perubahan')
