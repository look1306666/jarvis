const chat = document.getElementById('chat')
const input = document.getElementById('input')
const send = document.getElementById('send')
const voice = document.getElementById('voice')
const micBtn = document.getElementById('micBtn')
const typingEl = document.getElementById('typing')
const shortModeEl = document.getElementById('shortMode')
const shortCaption = document.getElementById('shortCaption')
const shortClose = document.getElementById('shortClose')
const particleCanvas = document.getElementById('particleCanvas')
const heroCaption = document.getElementById('heroCaption')
const heroAvatar = document.getElementById('heroAvatar')
const rings = document.querySelectorAll('.ring')

// Feature detection & progressive enhancement
const supportsSpeechSynthesis = 'speechSynthesis' in window
const supportsRecognition = ('webkitSpeechRecognition' in window) || ('SpeechRecognition' in window)
const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches

// Hide controls that aren't supported
if (!supportsSpeechSynthesis && voice) {
  voice.parentElement.style.display = 'none'
}
if (!supportsRecognition && micBtn) {
  micBtn.style.display = 'none'
}

// Mobile touch support: ensure tap targets are large enough
if (micBtn) {
  micBtn.addEventListener('touchstart', (e) => { e.preventDefault(); micBtn.click() }, { passive: false })
}

function showTyping(show){ if(typingEl) typingEl.hidden = !show }

// Browser SpeechRecognition (Web Speech API)
let recognition = null
let recognizing = false
if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition
  recognition = new SR()
  recognition.lang = 'en-US'
  recognition.interimResults = false
  recognition.maxAlternatives = 1
  recognition.onresult = (event) => {
    const t = event.results[0][0].transcript
    input.value = t
    sendMessage()
  }
  recognition.onerror = (e) => { console.warn('SpeechRecognition error', e) }
  recognition.onend = () => { recognizing = false; micBtn.textContent = '🎤' }
}

function addMessage(who, text) {
  const el = document.createElement('div')
  el.className = 'msg ' + who
  el.textContent = text
  chat.appendChild(el)
  // animate in
  requestAnimationFrame(()=> el.classList.add('show'))
  chat.scrollTop = chat.scrollHeight
}

async function sendMessage() {
  const text = input.value.trim()
  if (!text) return
  addMessage('user', text)
  input.value = ''
  try{
    showTyping(true)
    const resp = await fetch('/api/message', {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ message: text })
    })
    const data = await resp.json()
    const r = data.response || ''
    showTyping(false)
    // typewriter reveal effect
    await revealJarvisText(r)
    // if server asked short mode, open it
    if(data.short_caption){ openShortMode(data.short_caption) }
    if (voice.checked && 'speechSynthesis' in window) {
      const u = new SpeechSynthesisUtterance(r)
      window.speechSynthesis.speak(u)
    }
  }catch(e){
    showTyping(false)
    addMessage('jarvis', 'Error: could not reach server')
  }
}

async function revealJarvisText(text){
  // create empty element then type
  const el = document.createElement('div')
  el.className = 'msg jarvis'
  chat.appendChild(el)
  requestAnimationFrame(()=> el.classList.add('show'))
  let cur = ''
  for(let i=0;i<text.length;i++){
    cur += text[i]
    el.textContent = cur
    chat.scrollTop = chat.scrollHeight
    await new Promise(r=>setTimeout(r, 12 + Math.random()*30))
  }

  // Also update hero caption for a video-like effect
  if (heroCaption) await showHeroCaption(text)


async function showHeroCaption(text){
  if(!heroCaption) return
  heroCaption.textContent = ''
  heroCaption.style.opacity = '1'
  // pulse rings
  rings.forEach(r => r.style.transition = 'transform 420ms cubic-bezier(.2,.9,.2,1), opacity 420ms')
  rings.forEach((r,i) => { r.style.transform = 'scale(' + (1 + 0.03*(i+1)) + ')'; r.style.opacity = '0.95' })
  let cur = ''
  for(let i=0;i<text.length;i++){
    cur += text[i]
    heroCaption.textContent = cur
    await new Promise(r=>setTimeout(r, 16 + Math.random()*22))
  }
  // subtle settle
  setTimeout(()=> rings.forEach(r => { r.style.transform = 'scale(1)'; r.style.opacity = '0.85' }), 600)
}
send.addEventListener('click', sendMessage)
input.addEventListener('keydown', (e) => { if (e.key === 'Enter') sendMessage() })

micBtn.addEventListener('click', () => {
  if (!recognition) {
    alert('Browser SpeechRecognition not supported in this browser.')
    return
  }
  if (!recognizing) {
    recognition.start()
    recognizing = true
    micBtn.textContent = '⏹️'
  } else {
    recognition.stop()
    recognizing = false
    micBtn.textContent = '🎤'
  }
})

// greet animation
setTimeout(()=> addMessage('jarvis', 'Hello, I am Jarvis — how can I help?'), 600)

// Short mode control
function openShortMode(text){
  if(!shortModeEl) return
  shortCaption.textContent = text
  shortModeEl.hidden = false
  startParticles()
}

function closeShortMode(){
  if(!shortModeEl) return
  shortModeEl.hidden = true
  stopParticles()
}

if(shortClose) shortClose.addEventListener('click', closeShortMode)

// Keyboard shortcut: press 's' to toggle short mode
document.addEventListener('keydown', (e)=>{ if(e.key==='s') { if(shortModeEl && !shortModeEl.hidden) closeShortMode(); else openShortMode('Hello, welcome to Short Mode') } })

// Simple particle system
let particleCtx, particles = [], particleRAF
function startParticles(){
  if(!particleCanvas) return
  // Respect reduced motion preference
  if(prefersReducedMotion) return

  particleCanvas.width = innerWidth * (window.devicePixelRatio || 1)
  particleCanvas.height = innerHeight * (window.devicePixelRatio || 1)
  particleCanvas.style.width = innerWidth + 'px'
  particleCanvas.style.height = innerHeight + 'px'
  particleCtx = particleCanvas.getContext('2d')
  particleCtx.scale(window.devicePixelRatio || 1, window.devicePixelRatio || 1)

  // particle count scales down on narrow/low-power devices
  const base = innerWidth < 600 ? 14 : (innerWidth < 1000 ? 36 : 80)
  particles = []
  for(let i=0;i<base;i++) particles.push(randomParticle())
  cancelAnimationFrame(particleRAF)
  particleRAF = requestAnimationFrame(particleLoop)
}

function stopParticles(){ cancelAnimationFrame(particleRAF); if(particleCtx) particleCtx && particleCtx.clearRect(0,0,particleCanvas.width,particleCanvas.height) }

function randomParticle(){ return {x: Math.random()*innerWidth, y: Math.random()*innerHeight, r: 1+Math.random()*6, vx:(Math.random()-0.5)*(Math.random()*0.8), vy:(Math.random()-0.5)*(Math.random()*0.8), hue: 220+Math.random()*60} }

function particleLoop(){
  if(!particleCtx) return
  particleCtx.clearRect(0,0,particleCanvas.width,particleCanvas.height)
  for(const p of particles){
    p.x += p.vx; p.y += p.vy
    if(p.x<0) p.x = innerWidth; if(p.x>innerWidth) p.x=0
    if(p.y<0) p.y = innerHeight; if(p.y>innerHeight) p.y=0
    const g = particleCtx.createRadialGradient(p.x,p.y,0,p.x,p.y,p.r*3)
    g.addColorStop(0, `rgba(109,211,255,0.9)`)
    g.addColorStop(1, `rgba(106,92,255,0.0)`)
    particleCtx.fillStyle = g
    particleCtx.beginPath(); particleCtx.arc(p.x,p.y,p.r,0,Math.PI*2); particleCtx.fill()
  }
  particleRAF = requestAnimationFrame(particleLoop)
}

// Pause particle loop when tab not visible to save battery
document.addEventListener('visibilitychange', () => {
  if(document.hidden) cancelAnimationFrame(particleRAF)
  else if(shortModeEl && !shortModeEl.hidden) particleRAF = requestAnimationFrame(particleLoop)
})

// Expose short mode via a function the server can call indirectly
window.openShortMode = openShortMode

// Listen for postMessage events (from extension content script) to trigger short mode
window.addEventListener('message', (e) => {
  if (!e.data) return
  if (e.data.type === 'jarvis-short' && e.data.caption) {
    openShortMode(e.data.caption)
  }
})

// greet
addMessage('jarvis', 'Hello — type a message or use the mic in your browser.')
