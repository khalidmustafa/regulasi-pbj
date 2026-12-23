{
const $=i=>document.getElementById(i),s=$('salin'),q=$('saring-pasal');
s.onclick=async()=>{try{await navigator.clipboard.writeText(s.dataset.t);s.textContent='Tersalin'}catch{s.textContent='Gagal menyalin'}};
const buka=()=>{const d=location.hash.length>1&&$(location.hash.slice(1));if(d&&d.tagName==='DETAILS'){d.open=true;d.scrollIntoView()}};
buka();addEventListener('hashchange',buka);
if(q)q.oninput=()=>{const w=q.value.toLowerCase().trim(),a=[...document.querySelectorAll('.blok details')];let n=0;for(const d of a){d.hidden=!d.textContent.toLowerCase().includes(w);if(!d.hidden)n++}if(w&&n<6)for(const d of a)if(!d.hidden)d.open=true;$('nihil').hidden=n>0};
}
