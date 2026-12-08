const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const mb=$('#menu'),ul=$('#nav-list');
if(mb)mb.addEventListener('click',()=>{const o=ul.classList.toggle('open');mb.setAttribute('aria-expanded',o)});
$$('form[data-form]').forEach(f=>f.addEventListener('submit',async e=>{
  e.preventDefault();const m=$('.msg',f);m.className='msg on';
  if(!f.checkValidity()){m.textContent='Please fill in the required fields with valid details.';f.reportValidity();return}
  const d=Object.fromEntries(new FormData(f));if(d.website)return;delete d.website;
  const ep=f.dataset.endpoint,em=f.dataset.d?f.dataset.u+'@'+f.dataset.d:f.dataset.u;
  if(ep){try{const r=await fetch(ep,{method:'POST',headers:{'Content-Type':'application/json',Accept:'application/json'},body:JSON.stringify(d)});
    if(!r.ok)throw 0;f.reset();m.textContent='Thank you. Your message has been sent.'}catch(_){m.textContent='Sorry, sending failed. Please try again later.'}}
  else if(em&&!em.startsWith('YOUR_')){location.href='mailto:'+em+'?subject='+encodeURIComponent((d.subject||f.dataset.form)+' - website')+'&body='+encodeURIComponent(Object.entries(d).map(([k,v])=>k+': '+v).join('\n'));m.textContent='Your email app should open with the message ready to send.'}
  else m.textContent='This form is not connected yet. The site owner needs to set EMAIL or FORM_ENDPOINT in build.py (see README).';
}));
const q=$('#q');if(q)q.addEventListener('input',()=>{const v=q.value.toLowerCase();let n=0;
  $$('.post[data-t]').forEach(p=>{const s=p.dataset.t.includes(v);p.hidden=!s;n+=s});$('#none').hidden=n>0});
if(q){const p=new URLSearchParams(location.search).get('q');if(p){q.value=p;q.dispatchEvent(new Event('input'))}}
const hd=$('header.site');addEventListener('scroll',()=>hd.classList.toggle('scrolled',scrollY>8),{passive:true});
const rv=$$('main section:not(.hero),.post,.book');rv.forEach(e=>e.classList.add('rv'));
if('IntersectionObserver' in window){const io=new IntersectionObserver(es=>es.forEach(x=>{if(x.isIntersecting){x.target.classList.add('in');io.unobserve(x.target)}}),{threshold:.08});rv.forEach(e=>io.observe(e))}else rv.forEach(e=>e.classList.add('in'));
$$('[data-mail]').forEach(a=>{if(a.dataset.d){const m=a.dataset.u+'@'+a.dataset.d;a.href='mailto:'+m;a.textContent=m}});
