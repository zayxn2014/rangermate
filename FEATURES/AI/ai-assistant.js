// ── RangerMate AI — local knowledge-based assistant ──────
// No external API calls. All answers come from assistant-knowledge.json.
// Edit that file to change what the assistant knows and says.

const KNOWLEDGE_URL = 'assistant-knowledge.txt';
let KB = null; // { greeting, outOfScope, topics: [{ title, text }] }

// A handful of common words to ignore when matching, so matches are based
// on meaningful words rather than "the", "is", "what", etc.
const STOPWORDS = new Set([
  'the','a','an','is','are','was','were','be','been','to','of','in','on','for',
  'and','or','how','do','does','did','can','could','i','you','your','my','me',
  'what','where','when','why','which','it','this','that','with','about','use',
  'help','please','tell'
]);

function parseKnowledge(raw) {
  const lines = raw.split(/\r?\n/);
  let greeting = '';
  let outOfScope = '';
  const topics = [];
  let current = null;

  lines.forEach(line => {
    const greetMatch = line.match(/^GREETING:\s*(.*)$/i);
    const scopeMatch = line.match(/^OUT_OF_SCOPE:\s*(.*)$/i);
    const headingMatch = line.match(/^##\s*(.+)$/);

    if (greetMatch) {
      greeting = greetMatch[1].trim();
    } else if (scopeMatch) {
      outOfScope = scopeMatch[1].trim();
    } else if (headingMatch) {
      if (current) topics.push(current);
      current = { title: headingMatch[1].trim(), text: '' };
    } else if (current && line.trim()) {
      current.text += (current.text ? ' ' : '') + line.trim();
    }
  });
  if (current) topics.push(current);

  return { greeting, outOfScope, topics };
}

async function loadKnowledge() {
  try {
    const res = await fetch(KNOWLEDGE_URL);
    const raw = await res.text();
    KB = parseKnowledge(raw);
  } catch (err) {
    console.error('Failed to load assistant-knowledge.txt', err);
    KB = null;
  }
}

// ── STATE ────────────────────────────────────────────────
let chatSessions = JSON.parse(localStorage.getItem('ai-chat-sessions') || 'null') || [{ id: 0, title: 'New Chat', messages: [] }];
let activeSession = parseInt(localStorage.getItem('ai-active-session') || '0');

if (!chatSessions.find(s => s.id === activeSession)) {
  activeSession = chatSessions[0]?.id ?? 0;
}

const chat    = document.getElementById('chat');
const input   = document.getElementById('messageInput');
const sendBtn = document.getElementById('send-btn');
const usageLabel = document.getElementById('usage-label');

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

// ── USAGE UI (kept, but no daily API cost concern anymore — still useful for pacing) ──
const DAILY_MESSAGE_LIMIT = 50;
const USAGE_STORAGE_KEY = 'ai-usage-tracker';

function todayKey() {
  const d = new Date();
  return `${d.getFullYear()}-${d.getMonth() + 1}-${d.getDate()}`;
}

function getUsage() {
  let usage = JSON.parse(localStorage.getItem(USAGE_STORAGE_KEY) || 'null');
  const key = todayKey();
  if (!usage || usage.date !== key) {
    usage = { date: key, count: 0 };
    localStorage.setItem(USAGE_STORAGE_KEY, JSON.stringify(usage));
  }
  return usage;
}

function incrementUsage() {
  const usage = getUsage();
  usage.count += 1;
  localStorage.setItem(USAGE_STORAGE_KEY, JSON.stringify(usage));
  return usage;
}

function remainingMessages() {
  return Math.max(0, DAILY_MESSAGE_LIMIT - getUsage().count);
}

function limitReached() {
  return remainingMessages() <= 0;
}

function updateUsageUI() {
  const remaining = remainingMessages();
  if (usageLabel) {
    usageLabel.textContent = `${remaining} / ${DAILY_MESSAGE_LIMIT} messages left today`;
    usageLabel.classList.toggle('usage-low', remaining <= 5 && remaining > 0);
    usageLabel.classList.toggle('usage-empty', remaining <= 0);
  }
  if (limitReached()) {
    input.disabled = true;
    sendBtn.disabled = true;
    input.placeholder = "Daily limit reached — try again tomorrow";
  } else {
    input.disabled = false;
    sendBtn.disabled = false;
    input.placeholder = "Ask me anything about RangerMate…";
  }
}

// ── LOCAL ANSWER MATCHING ─────────────────────────────────
// Scores each feature/FAQ entry by how many of its keywords appear
// in the user's message, and returns the best match (if any).
function extractWords(str) {
  return (str.toLowerCase().match(/[a-z0-9']+/g) || [])
    .filter(w => w.length > 1 && !STOPWORDS.has(w));
}

function findAnswer(userText) {
  if (!KB) {
    return "I'm still loading my knowledge file — please try again in a moment.";
  }

  const queryWords = extractWords(userText);
  if (queryWords.length === 0) {
    return KB.outOfScope || "Could you rephrase that? I can help with using RangerMate's features.";
  }

  let best = null;
  let bestScore = 0;

  (KB.topics || []).forEach(topic => {
    const topicWords = extractWords(topic.title + ' ' + topic.text);
    let score = 0;
    queryWords.forEach(w => {
      if (topicWords.includes(w)) score++;
    });
    if (score > bestScore) {
      bestScore = score;
      best = topic.text;
    }
  });

  if (best && bestScore > 0) {
    return best;
  }

  return KB.outOfScope ||
    "I can only help with using RangerMate. Try asking about the Study Planner, Focus Timer, Progress Tracker, Notes, Quiz, Flashcards, Study Resources, or To-Do List.";
}

// ── SEND MESSAGE ─────────────────────────────────────────
async function sendMessage() {
  const text = input.value.trim();
  if (!text) return;

  if (limitReached()) {
    addMessage("You've reached today's limit of " + DAILY_MESSAGE_LIMIT + " messages. Please come back tomorrow!", 'bot');
    updateUsageUI();
    return;
  }

  input.value = '';
  input.style.height = 'auto';
  sendBtn.disabled = true;

  addMessage(text, 'user');
  incrementUsage();
  updateUsageUI();

  const session = chatSessions.find(s => s.id === activeSession);
  session.messages.push({ role: 'user', content: text });

  if (session.title === 'New Chat') {
    session.title = text.slice(0, 28) + (text.length > 28 ? '…' : '');
    renderSidebar();
  }

  saveToStorage();
  showTyping();

  // Small delay so it feels like a real response rather than instant lookup
  await new Promise(r => setTimeout(r, 350));

  const reply = findAnswer(text);
  session.messages.push({ role: 'assistant', content: reply });

  removeTyping();
  addMessage(reply, 'bot');
  saveToStorage();

  updateUsageUI();
  if (!limitReached()) input.focus();
}

// ── CHAT MANAGEMENT ──────────────────────────────────────
function newChat() {
  if (limitReached()) {
    updateUsageUI();
    return;
  }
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
  const greeting = KB?.greeting ||
    "👋 Hi! I'm RangerMate AI. Ask me about any feature in the app!";
  chat.innerHTML = `<div class="msg msg-bot">${greeting}</div>`;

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
(async function init() {
  await loadKnowledge();
  renderChatArea();
  renderSidebar();
  updateUsageUI();
  lucide.createIcons();
})();