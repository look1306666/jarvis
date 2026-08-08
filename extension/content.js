// Content script: relay messages from extension to page window
chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
  if (msg && msg.type === 'jarvis-short') {
    // post to page so page-level code can pick it up
    window.postMessage({ type: 'jarvis-short', caption: msg.caption }, '*')
    sendResponse({ ok: true })
  }
});

// Also accept messages from the page if needed (not used currently)
window.addEventListener('message', (e) => {
  // noop
})
