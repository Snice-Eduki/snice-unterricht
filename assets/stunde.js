(() => {
  const section = document.querySelector('#einstieg')
  const key = document.querySelector('#key')
  const answer = document.querySelector('#answer')
  const places = new Set([...key.querySelectorAll('tbody tr')].map(tr=>tr.cells[1].textContent))
  const buttons = []
  const marked = () => buttons.filter(b=>b.getAttribute('aria-pressed')==='true')
  const feedback = () => {
    const n=marked().length
    answer.textContent = n+' von '+places.size+' Orten ausgewählt.'
    document.querySelector('#check').disabled=n!==places.size
  }
  for(const name of section.querySelectorAll('.wordset span')){
    const button=document.createElement('button')
    button.type='button'
    button.textContent=name.textContent
    button.setAttribute('aria-pressed','false')
    button.addEventListener('click',()=>{
      const active=button.getAttribute('aria-pressed')==='true'
      if(!active && marked().length===places.size){
        answer.textContent='Schon sechs markiert. Wähle erst einen Begriff ab, um ihn zu tauschen.'
        return
      }
      button.setAttribute('aria-pressed',String(!active))
      feedback()
    })
    buttons.push(button)
    name.replaceWith(button)
  }
  document.querySelector('#check').addEventListener('click',()=>{
    const chosen=marked()
    const n=chosen.filter(b=>places.has(b.textContent)).length
    answer.textContent=n===places.size?'Alle sechs Orte stimmen! Könnt ihr jedem Ort ein Fest aus der Tabelle zuordnen?':
      n+' von sechs richtig. Schau noch einmal auf „'+chosen.find(b=>!places.has(b.textContent)).textContent+'“. Das ist ein Fest. Tausche es gegen einen Ort.'
  })
  document.querySelector('#resetWords').addEventListener('click',()=>{
    buttons.forEach(b=>b.setAttribute('aria-pressed','false'))
    key.open=false
    feedback()
    buttons[0].focus()
  })
  const print=section.querySelector('.print')
  print.addEventListener('click',()=>window.print())
  print.hidden=false
  document.querySelector('#controls').hidden=false
  feedback()
})()
