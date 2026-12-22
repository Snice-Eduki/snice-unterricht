(() => {
  const keys = [...new Set((new URLSearchParams(location.search).get('merken')||'').split(',').filter(k=>/^\d{1,12}$/.test(k)))].slice(0,100)
  if(!keys.length)return
  for(const a of document.querySelectorAll('header a[href^="../"]')){
    const u=new URL(a.href)
    u.searchParams.set('merken',keys.join(','))
    a.href=u.href
  }
})()
