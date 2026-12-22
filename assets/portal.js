(() => {
  const page=document.body.dataset.page, one=s=>document.querySelector(s), all=s=>document.querySelectorAll(s)
  const saved=one('.saved'), menu=one('.menu'), base=location.pathname.includes('/material/')?'../':''
  const params=new URLSearchParams(location.search), list=page==='materialien' && params.get('liste')==='1'
  const keys=['2380431','2375738','2380781','2379776','2376113','2295986']
  const basket=new Set((params.get('merken')||'').split(',').filter(k=>/^\d{1,12}$/.test(k)).slice(0,100))
  const form=one('.filters'), query=form?.elements.q, grade=form?.elements.klasse, subject=form?.elements.fach
  let db, limit=24
  function urlFor(a) {
    const u=new URL(a.href)
    if(basket.size)u.searchParams.set('merken',[...basket].join(','))
    else u.searchParams.delete('merken')
    return u.href
  }
  function reflect(){
    saved.querySelector('em').textContent=basket.size?' '+basket.size:''
    saved.setAttribute('aria-label','Merkliste, '+basket.size+' Einträge')
    for(const a of all('a[href]')){
      if(a.origin!==location.origin || a.getAttribute('href').startsWith('#'))continue
      if((basket.size||a.search.includes('merken='))&&(/\/(index|ig|materialien|kostenlos|materialpakete)\.html$/.test(a.pathname)||keys.some(k=>a.pathname.includes('/material/'+k+'-')))) a.href=urlFor(a)
    }
    const search=one('.search')
    if(search){
      search.querySelector('[name=merken]')?.remove()
      if(basket.size){
        const hidden=document.createElement('input')
        hidden.type='hidden';hidden.name='merken';hidden.value=[...basket].join(',');search.append(hidden)
      }
    }
    for(const b of all('[data-key]')){
      b.hidden=false
      const on=basket.has(b.dataset.key)
      b.setAttribute('aria-pressed',String(on))
      b.textContent=b.classList.contains('mark')?(on?'★ Gemerkt':'☆ Merken'):(on?'★':'☆')
      b.title=on?'Von der Merkliste entfernen':'Auf die Merkliste'
      b.disabled=!on&&basket.size>=100
      if(b.disabled)b.title='Merkliste voll (100 Einträge)'
    }
    if(form&&list)one('#url').value=saved.href
  }
  document.addEventListener('keydown',e=>{if(e.key==='Escape'&&menu.open){menu.open=false;menu.querySelector('summary').focus()}})
  document.addEventListener('click',e=>{
    if(!menu.contains(e.target)||e.target.closest('a'))menu.open=false
    const b=e.target.closest('button[data-key]')
    if(!b)return
    const k=b.dataset.key
    if(basket.has(k))basket.delete(k);else if(basket.size<100)basket.add(k)
    history.replaceState(null,'',urlFor(location))
    if(list&&db)draw()
    reflect()
    const old=one('.notice')
    if(old)old.remove()
    const n=document.createElement('div')
    n.className='notice';n.setAttribute('role','status')
    n.textContent=basket.has(k)?'Gemerkt. ': 'Entfernt. '
    const a=document.createElement('a');a.href=saved.href;a.textContent='Zur Merkliste →';n.append(a);document.body.append(n)
    setTimeout(()=>n.remove(),3400)
  })
  reflect()
  if(!form)return
  const filter={materialien:1,materialpakete:2,kostenlos:4}[page]
  const setFields=()=>{
    const p=new URLSearchParams(location.search)
    for(const f of [query,subject,grade]){
      f.value=p.get(f.name)||''
      if(f.selectedIndex===-1)f.selectedIndex=0
    }
  }
  setFields()
  if(list){
    one('h1').textContent='Deine Merkliste'
    one('#intro').textContent='Markiere Materialien mit dem Stern und speichere den Link für später.'
    one('#share').hidden=false
    one('#copy').onclick=async()=>{
      try{await navigator.clipboard.writeText(saved.href);one('#copy').textContent='Link kopiert'}
      catch{one('#url').hidden=false;one('#url').select()}
    }
  }
  function clean(t){
    return t.toLowerCase().replace(/ä/g,'ae').replace(/ö/g,'oe').replace(/ü/g,'ue').replace(/ß/g,'ss').normalize('NFD').replace(/\p{M}/gu,'').replace(/[^a-z0-9]+/g,' ').trim()
  }
  const el=(tag,txt,cls='')=>{const x=document.createElement(tag);x.textContent=txt;x.className=cls;return x}
  function draw(){
    const words=clean(query.value).replace(/\b(\d{1,2}) (?:klasse|jahrgangsstufe)\b/g,'kl$1').replace(/\b(?:klasse|kl|jahrgangsstufe|jahrgang)\s*(\d{1,2})\b/g,'kl$1').split(' ').filter(w=>w&&!['von','der','das','und','mit','die','im','zu','in','fuer'].includes(w))
    const result=db.filter(x=>(list?basket.has(x[0]):x[5]&filter)&&(!grade.value||x[3].includes(+grade.value))&&(!subject.value||subject.value===x[2])&&words.every(w=>/^kl\d+$/.test(w)?x[3].includes(+w.slice(2)):x[7].includes(w)))
    const grid=one('#results')
    grid.replaceChildren()
    const highlight=x=>keys.includes(x[0])?keys.indexOf(x[0]):-1
    result.sort((a,b)=>(highlight(a)<0?9:highlight(a))-(highlight(b)<0?9:highlight(b)))
    one('#count').textContent=result.length.toLocaleString('de-DE')+' Treffer'
    one('#more').hidden=limit>=result.length
    one('#reset').hidden=!(grade.value||query.value||subject.value)
    for(const [id,title,sub,kl,url,flags,plan] of result.slice(0,limit)){
      const card=el('article','', 'hit')
      const a=el('a','');a.href=url
      const extra=(flags&4)?'Kostenlos':(flags&2)?'Paket':''
      a.append(el('small',[sub,kl.length?'Kl. '+kl.join(', '):'',extra].filter(Boolean).join(' · ')))
      a.append(el('h3',title))
      if(plan)a.append(el('span','Mit Lehrplanbezug'))
      a.append(el('strong',url.startsWith('https:')?'Auf eduki ansehen ↗':'Zum Material →'))
      const b=el('button','☆','star');b.type='button';b.dataset.key=id;b.setAttribute('aria-label',title+' merken')
      card.append(a,b);grid.append(card)
    }
    if(!result.length){
      const empty=el('p',list&&!basket.size?'Noch nichts gemerkt. Wähle im Katalog den Stern an einem Material.':'Keine Treffer. Versuche ein kürzeres Stichwort oder lösche die Filter.')
      const a=el('a',' Zum Gesamtkatalog →');a.href='materialien.html';empty.append(a);grid.append(empty)
    }
    one('#spare').hidden=true;one('#live').hidden=false
    if(list){one('#copy').textContent='Link kopieren';one('#url').hidden=true}
    reflect()
  }
  function update(){
    clearTimeout(timer)
    const u=new URL(location.href)
    for(const f of [query,grade,subject]){
      if(f.value.trim())u.searchParams.set(f.name,f.value.trim());else u.searchParams.delete(f.name)
    }
    history.replaceState(null,'',u.href)
    for(const a of all('.tabs a')){
      const target=new URL(a.href)
      for(const f of [query,subject,grade]){
        if(f.value)target.searchParams.set(f.name,f.value);else target.searchParams.delete(f.name)
      }
      a.href=target.href
    }
    limit=24;if(db)draw()
  }
  form.onsubmit=e=>{e.preventDefault();update()}
  grade.onchange=subject.onchange=update
  let timer
  query.oninput=()=>{clearTimeout(timer);timer=setTimeout(update,160)}
  one('#reset').onclick=()=>{query.value=grade.value=subject.value='';update();query.focus()}
  one('#more').onclick=()=>{limit+=24;draw();one('#results').children[limit-24]?.querySelector('a').focus()}
  async function start(){
    try{
      const data=window.SNICE_PREVIEW||await fetch(base+'assets/portal-katalog.json').then(r=>r.json())
      db=data.map(x=>{
        const plan=x[6]
        const labels=[plan?'Lehrplan Lehrplanbezug Kompetenz':'',plan.includes('Nordrhein-Westfalen')?'NRW Kernlehrplan':'',plan.includes('Baden-Württemberg')?'BW Bildungsplan':'',plan.includes('Bayern')?'BY LehrplanPLUS':'',plan.includes('Sachsen ·')?'SN':'',plan.includes('Brandenburg')?'BE BB Rahmenlehrplan':'',x[2]==='Mathematik'?'Mathe':'']
        return [...x,clean([x[1],x[2],plan,...labels,x[5]&4?'gratis kostenlos':'',x[5]&2?'paket':''].join(' '))]
      })
      update()
    }catch(error){
      one('#spare p').textContent='Der Katalog konnte nicht geladen werden. Die Auswahl unten ist direkt verlinkt.'
      console.error(error)
    }
  }
  start()
})()
