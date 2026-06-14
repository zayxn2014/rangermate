// ── CONFIG ──────────────────────────────────────────────
const OPENAI_API_KEY = 'sk-REDACTED_OPENAI_API_KEY'; // Replace with your key
const MODEL = 'gpt-4o-mini';
const SYSTEM_PROMPT = `You are a helpful study assistant. Help students with explanations, 
summaries, practice questions, study tips, and any academic topics. 
Be clear, concise, and encouraging.`;

// ── STATE ────────────────────────────────────────────────
let chatSessions = JSON.parse(localStorage.getItem('ai-chat-sessions') || 'null') || [{ id: 0, title: 'New Chat', messages: [] }];
let activeSession = parseInt(localStorage.getItem('ai-active-session') || '0');

// Make sure activeSession still exists (could have been deleted)
if (!chatSessions.find(s => s.id === activeSession)) {
  activeSession = chatSessions[0]?.id ?? 0;
}

const chat    = document.getElementById('chat');
const input   = document.getElementById('messageInput');
const sendBtn = document.getElementById('send-btn');

// ── PERSIST ──────────────────────────────────────────────
function saveToStorage() {
  localStorage.setItem('ai-chat-sessions', JSON.stringify(chatSessions));
  localStorage.setItem('ai-active-session', String(activeSession));
}

// ── AUTO-RESIZE TEXTAREA ─────────────────────────────────
input.addEventListener('input', () => {
  input.style.height = 'auto';
  input.style.height = Math.min(input.scrollHeight, 120) + 'px';
});

input.addEventListener('keydown', (e) => {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault();
    sendMessage();
  }
});

// ── HELPERS ──────────────────────────────────────────────
function scrollBottom() {
  chat.scrollTop = chat.scrollHeight;
}

function addMessage(text, role) {
  const div = document.createElement('div');
  div.className = 'msg ' + (role === 'user' ? 'msg-user' : 'msg-bot');
  div.textContent = text;
  chat.appendChild(div);
  scrollBottom();
  return div;
}

function showTyping() {
  const div = document.createElement('div');
  div.className = 'msg msg-bot typing';
  div.id = 'typing-indicator';
  div.innerHTML = '<span></span><span></span><span></span>';
  chat.appendChild(div);
  scrollBottom();
}

function removeTyping() {
  const t = document.getElementById('typing-indicator');
  if (t) t.remove();
}

// ── SEND MESSAGE ─────────────────────────────────────────
async function sendMessage() {
  const text = input.value.trim();
  if (!text) return;

  input.value = '';
  input.style.height = 'auto';
  sendBtn.disabled = true;

  addMessage(text, 'user');

  const session = chatSessions.find(s => s.id === activeSession);
  session.messages.push({ role: 'user', content: text });

  // Auto-title from first message
  if (session.title === 'New Chat') {
    session.title = text.slice(0, 28) + (text.length > 28 ? '…' : '');
    renderSidebar();
  }

  saveToStorage();
  showTyping();

  try {
    const response = await fetch('https://api.openai.com/v1/chat/completions', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${OPENAI_API_KEY}`
      },
      body: JSON.stringify({
        model: MODEL,
        messages: [
          { role: 'system', content: SYSTEM_PROMPT },
          ...session.messages
        ]
      })
    });

    const data = await response.json();

    if (!response.ok) throw new Error(data.error?.message || 'API error');

    const reply = data.choices[0].message.content;
    session.messages.push({ role: 'assistant', content: reply });

    removeTyping();
    addMessage(reply, 'bot');
    saveToStorage();

  } catch (err) {
    removeTyping();
    addMessage('⚠️ Error: ' + err.message, 'bot');
  }

  sendBtn.disabled = false;
  input.focus();
}

// ── CHAT MANAGEMENT ──────────────────────────────────────
function newChat() {
  const id = Date.now();
  chatSessions.unshift({ id, title: 'New Chat', messages: [] });
  activeSession = id;
  saveToStorage();
  renderChatArea();
  renderSidebar();
  input.focus();
}

function switchChat(id) {
  activeSession = id;
  saveToStorage();
  renderChatArea();
  renderSidebar();
}

function deleteChat(id, e) {
  e.stopPropagation();
  chatSessions = chatSessions.filter(s => s.id !== id);

  if (chatSessions.length === 0) {
    chatSessions = [{ id: Date.now(), title: 'New Chat', messages: [] }];
  }

  if (activeSession === id) {
    activeSession = chatSessions[0].id;
  }

  saveToStorage();
  renderChatArea();
  renderSidebar();
}

function renderChatArea() {
  const session = chatSessions.find(s => s.id === activeSession);
  chat.innerHTML = `<div class="msg msg-bot">👋 Hello! I'm your Study AI assistant powered by OpenAI. Ask me anything — explanations, summaries, practice questions, or study tips!</div>`;

  if (session) {
    session.messages.forEach(m => {
      const div = document.createElement('div');
      div.className = 'msg ' + (m.role === 'user' ? 'msg-user' : 'msg-bot');
      div.textContent = m.content;
      chat.appendChild(div);
    });
  }

  scrollBottom();
}

function renderSidebar() {
  const history = document.getElementById('chat-history');
  history.innerHTML = `<p class="history-label">Recent</p>`;

  chatSessions.forEach(s => {
    const div = document.createElement('div');
    div.className = 'chat-item' + (s.id === activeSession ? ' active' : '');
    div.style.cssText = 'display:flex; align-items:center; justify-content:space-between; gap:6px;';
    div.onclick = () => switchChat(s.id);

    const title = document.createElement('span');
    title.textContent = s.title;
    title.style.cssText = 'overflow:hidden; text-overflow:ellipsis; white-space:nowrap; flex:1;';

    const del = document.createElement('button');
    del.innerHTML = '<svg xmlns="http://www.w3.org/2000/svg" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 6 5 6 21 6"/><path d="M19 6l-1 14H6L5 6"/><path d="M10 11v6"/><path d="M14 11v6"/><path d="M9 6V4h6v2"/></svg>';
    del.style.cssText = 'background:none; border:none; cursor:pointer; color:#4a4660; padding:2px; flex-shrink:0; display:flex; align-items:center; opacity:0; transition:opacity 0.15s;';
    del.onclick = (e) => deleteChat(s.id, e);

    div.addEventListener('mouseenter', () => del.style.opacity = '1');
    div.addEventListener('mouseleave', () => del.style.opacity = '0');

    div.appendChild(title);
    div.appendChild(del);
    history.appendChild(div);
  });
}

// ── INIT ─────────────────────────────────────────────────
renderChatArea();
renderSidebar();
lucide.createIcons();