{
const $=i=>document.getElementById(i),e=s=>String(s).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt()+';'),KS=['kel','jenis','y','s'];
const norm=s=>s.toLowerCase().replace(/\bpermenkeu\b/g,'pmk').replace(/\b(perlem|perka) lkpp\b|\bperlem\b/g,'peraturan lkpp').replace(/\b(nomor|no|tahun|tentang)\b\.?/g,' ').replace(/[^\p{L}\d]+/gu,' ').trim();
const kls=s=>s==='Berlaku'?'':/^Berlaku|sebagian/.test(s)?'u':'x';
const cocok=(t,q)=>q.every(w=>/^\d+$/.test(w)?t.w.has(w):t.x.includes(w));
let R=[],P=null,PJ=null,n=30;
const muat=f=>fetch('../data/'+f).then(r=>{if(!r.ok)throw 0;return r.json()});
const muatPasal=()=>PJ||(PJ=muat('pasal.json').then(a=>P=new Map(a.map(([k,v])=>[k,v.map(p=>[...p,norm(p[2])])]))).catch(x=>{PJ=null;throw x}));
const baris=r=>`<li class="r"><div class="k"><h3><a href="../${r.id}/">${e(r.kode)}</a></h3><span class="s ${kls(r.s)}">${e(r.s)}</span></div><p>${e(r.tentang)}</p>${r.hit||''}</li>`;
function kutip(t,ws){const l=t.toLowerCase(),re=new RegExp('('+ws.map(w=>w.replace(/[^\p{L}\d]/gu,'')).filter(Boolean).join('|')+')','gi');
 const fr=l.search(new RegExp(ws.join('[^\\p{L}\\d]+'),'u'));const i=Math.max(0,fr-70),c=t.slice(i,i+230);
 return (i?'…':'')+c.split(re).map((x,j)=>j%2?`<mark>${e(x)}</mark>`:e(x)).join('')+(t.length>i+230?'…':'')}
function alamat(){const p=new URLSearchParams();const q=$('q').value.trim();if(q)p.set('q',q);if($('isi').checked)p.set('isi','1');for(const k of KS)if($('s-'+k).value)p.set(k,$('s-'+k).value);const s=p.toString();try{history.replaceState(null,'',s?'?'+s:location.pathname)}catch{}}
function hasil(){
 alamat();const ws=norm($('q').value).split(' ').filter(Boolean),dalam=$('isi').checked&&ws.length;
 if(dalam&&!P){$('jml').textContent='Memuat isi pasal…';$('hasil').innerHTML='';$('lagi').hidden=true;muatPasal().then(hasil,()=>{$('jml').textContent='Isi pasal gagal dimuat. Coba lagi.'});return}
 const F=Object.fromEntries(KS.map(k=>[k,$('s-'+k).value])),a=R.filter(r=>KS.every(k=>!F[k]||String(r[k])===F[k]));
 let ju=a.filter(r=>cocok(r.ix,ws)).sort((x,y)=>(ws.length?cocok(y.ik,ws)-cocok(x.ik,ws):0)||y.y-x.y||(y.mulai>x.mulai?1:y.mulai<x.mulai?-1:0));
 if(dalam){const fr=ws.join(' '),pos=new Map(ju.map((r,i)=>[r.id,i])),tb=[];
  for(const r of a){const h=(P.get(r.id)||[]).filter(p=>p[3].includes(fr));if(!h.length)continue;
   const o={...r,nh:h.length,hit:h.slice(0,2).map(p=>`<div class="pas"><b><a href="../${r.id}/#${p[0].toLowerCase()}">${e(p[1])}</a></b><br>${kutip(p[2],ws)}</div>`).join('')+(h.length>2?`<p class="m">${h.length-2} kutipan lain memuat kata ini</p>`:'')};
   pos.has(r.id)?ju[pos.get(r.id)]=o:tb.push(o)}
  const b=r=>/^Berlaku/.test(r.s);ju=ju.concat(tb).sort((x,y)=>!!y.nh-!!x.nh||b(y)-b(x)||(y.nh||0)-(x.nh||0))}
 $('jml').textContent=ju.length?ju.length+' regulasi':'Tidak ada regulasi yang cocok';
 $('hasil').innerHTML=ju.length?ju.slice(0,n).map(baris).join(''):'<li class="r">Coba kata yang lebih pendek, hapus saringan, atau centang "Cari juga di isi pasal".</li>';
 $('lagi').hidden=ju.length<=n}
const awal=()=>{n=30;hasil()};
const p=new URLSearchParams(location.search);$('q').value=p.get('q')||'';$('isi').checked=p.get('isi')==='1';for(const k of KS)$('s-'+k).value=p.get(k)||'';
muat('regulasi.json').then(a=>{const i=s=>{const x=norm(s);return{x,w:new Set(x.split(' '))}};R=a;for(const r of R){r.ik=i(r.kode+' '+r.jenis+' '+r.y);r.ix=i(r.kode+' '+r.jenis+' '+r.y+' '+r.judul)}
 $('f').onsubmit=x=>{x.preventDefault();awal()};$('q').oninput=awal;$('isi').onchange=awal;for(const k of KS)$('s-'+k).onchange=awal;
 $('hapus').onclick=()=>{$('q').value='';for(const k of KS)$('s-'+k).value='';awal()};$('lagi').onclick=()=>{n+=30;hasil()};awal()
}).catch(()=>{$('jml').textContent='Pencarian gagal dimuat. Daftar lengkap tetap tampil di bawah.'});
}
