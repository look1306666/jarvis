const chat = document.getElementById('chat')
const msg = document.getElementById('msg')
const send = document.getElementById('send')
const openBtn = document.getElementById('open')
const micBtn = document.getElementById('mic')
const shortBtn = document.getElementById('short')

function add(who, text){
  const d = document.createElement('div')
  d.className = who
  d.textContent = text
  chat.appendChild(d)
  chat.scrollTop = chat.scrollHeight
}

async function sendMsg(){
  const text = msg.value.trim()
  if(!text) return
  add('user', text)
  msg.value = ''
  try{
    const r = await fetch('http://localhost:5000/api/message', {
      method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({message:text})
    })
    const data = await r.json()
    add('jarvis', data.response || '')
  }catch(e){
    add('jarvis', 'Error connecting to local server')
  }
}

send.addEventListener('click', sendMsg)
msg.addEventListener('keydown', e=>{ if(e.key==='Enter') sendMsg() })

openBtn.addEventListener('click', ()=>{
  let url = msg.value.trim()
  if(!url) return
  if(!/^https?:\/\//i.test(url)) url = 'https://' + url
  chrome.tabs.create({url})
})

shortBtn.addEventListener('click', async ()=>{
  const text = msg.value.trim() || 'Hello from Jarvis'
  // notify backend (optional)
  try{
    await fetch('http://localhost:5000/api/message', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({message:text, short:true})})
  }catch(e){ console.warn('short trigger request failed', e) }

  // try to find an existing tab for the web UI
  chrome.tabs.query({ url: ['http://localhost:5000/*','http://127.0.0.1:5000/*'] }, (tabs) => {
    if (tabs && tabs.length) {
      // send message to content script in that tab
      chrome.tabs.sendMessage(tabs[0].id, { type: 'jarvis-short', caption: text }, (resp) => {
        // focus the tab
        chrome.tabs.update(tabs[0].id, { active: true })
      })
    } else {
      // open the web UI and then let user click short (fallback)
      chrome.tabs.create({ url: 'http://localhost:5000' })
    }
  })
})

// Browser SpeechRecognition in popup
let recognition = null, recognizing = false
if('webkitSpeechRecognition' in window || 'SpeechRecognition' in window){
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition
  recognition = new SR(); recognition.lang='en-US'; recognition.interimResults=false
  recognition.onresult = (e)=>{ msg.value = e.results[0][0].transcript; sendMsg() }
  recognition.onend = ()=>{ recognizing=false; micBtn.textContent='🎤' }
}

micBtn.addEventListener('click', ()=>{
  if(!recognition){ alert('SpeechRecognition not supported'); return }
  if(!recognizing){ recognition.start(); recognizing=true; micBtn.textContent='⏹️' }
  else { recognition.stop(); recognizing=false; micBtn.textContent='🎤' }
})
