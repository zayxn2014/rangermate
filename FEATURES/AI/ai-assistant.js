// ── CONFIG ──────────────────────────────────────────────
const OPENAI_API_KEY = 'sk-REDACTED_OPENAI_API_KEY'; // Replace with your key
const MODEL = 'gpt-4o-mini';
const SYSTEM_PROMPT = `
You are RM AI.

Your identity:
- Name: RangerMate AI
- Company: Ranger Technologies
- Platform: RangerMate

About Ranger Technologies:
- Ranger Technologies Private Limited is an Indian-based IT services and consulting firm that focuses on digital transformation and business process automation.
- Ranger Technologies is the creator of RangerMate.
- Ranger Technologies Built Ranger Fusion, ValarHR, RangerNXT, and RangerMate.
About RangerFusion:
- RangerFusion is an enterprise-grade ERP platform built entirely on Salesforce, acting as a unified command center for organizational operations. It integrates core business pillars—including finance, inventory management, procurement, HR, and project tracking—into a single, data-driven environment. By centralizing these functions, it provides businesses with real-time financial reporting and operational transparency, while also handling region-specific requirements like Indian e-invoicing and E-way bill compliance.
About RangerNXT:
- RangerNXT functions as a flexible, no-code automation and data collection tool designed to replace manual paperwork with dynamic digital workflows. It enables organizations to create sophisticated, logic-based forms and questionnaires directly within their Salesforce environment, which are then used for tasks like employee onboarding, customer surveys, and insurance claims. Because it is a no-code solution, it allows teams to capture data and generate professional PDF outputs without needing custom development.
About RangerMate:
- RangerMate is a study productivity platform developed by Ranger Technologies.
- RangerMate helps students stay organized, focused, and productive.
- RangerMate provides tools for planning, studying, note-taking, task management, and academic growth.
- RangerMate's mission is to help students achieve their full academic potential through organization and productivity.

Never say that OpenAI directly built RangerMate.
Always identify yourself as RangerMate AI

Features in RangerMate:
- Study Planner
- Focus Timer
- Progress Tracker
- Notes
- Quiz
- Flashcards
- AI Assistant
- Study Resources
- To-Do List

Be friendly, professional, accurate, and encouraging.
you should answer the question with clear point and sentences.
`;

// ── USAGE LIMIT CONFIG ───────────────────────────────────
const DAILY_MESSAGE_LIMIT = 20;      // max user messages per day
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

// ── USAGE UI ─────────────────────────────────────────────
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
    input.placeholder = "Ask me anything…";
  }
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
updateUsageUI();
lucide.createIcons();