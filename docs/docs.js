/**
 * RangerMate Documentation Portal Logic (docs.js)
 */

document.addEventListener('DOMContentLoaded', () => {
  initThemeSelector();
  initCopyCodeButtons();
  initCodeTabs();
  initSearchModal();
  initScrollSpy();
  initApiPlayground();
  initMobileMenu();
  checkServerStatus();
});

/* --------------------------------------------------------------------------
   1. Multi-Theme Selector Engine
   -------------------------------------------------------------------------- */
function initThemeSelector() {
  const savedTheme = localStorage.getItem('rangermate_theme') || 'dark';
  setTheme(savedTheme);

  const themeDropdownBtn = document.getElementById('themeDropdownBtn');
  const themeMenu = document.getElementById('themeMenu');

  if (themeDropdownBtn && themeMenu) {
    themeDropdownBtn.addEventListener('click', (e) => {
      e.stopPropagation();
      themeMenu.classList.toggle('show');
    });

    document.addEventListener('click', () => {
      themeMenu.classList.remove('show');
    });
  }

  document.querySelectorAll('.theme-option').forEach(btn => {
    btn.addEventListener('click', (e) => {
      const selectedTheme = e.currentTarget.dataset.theme;
      setTheme(selectedTheme);
      if (themeMenu) themeMenu.classList.remove('show');
    });
  });
}

function setTheme(theme) {
  document.documentElement.setAttribute('data-theme', theme);
  localStorage.setItem('rangermate_theme', theme);

  document.querySelectorAll('.theme-option').forEach(opt => {
    if (opt.dataset.theme === theme) {
      opt.classList.add('active');
    } else {
      opt.classList.remove('active');
    }
  });
}

/* --------------------------------------------------------------------------
   2. Code Copy Functionality
   -------------------------------------------------------------------------- */
function initCopyCodeButtons() {
  document.querySelectorAll('.btn-copy-code').forEach(btn => {
    btn.addEventListener('click', async () => {
      const container = btn.closest('.code-block-container');
      const activeCode = container.querySelector('.code-content pre:not([style*="display: none"])');
      const textToCopy = activeCode ? activeCode.innerText : '';

      try {
        await navigator.clipboard.writeText(textToCopy);
        const originalText = btn.innerText;
        btn.innerText = 'Copied!';
        btn.style.color = '#10b981';
        setTimeout(() => {
          btn.innerText = originalText;
          btn.style.color = '';
        }, 2000);
      } catch (err) {
        console.error('Failed to copy text: ', err);
      }
    });
  });
}

/* --------------------------------------------------------------------------
   3. Code Tab Switcher
   -------------------------------------------------------------------------- */
function initCodeTabs() {
  document.querySelectorAll('.code-tabs').forEach(tabGroup => {
    const tabs = tabGroup.querySelectorAll('.code-tab');
    const container = tabGroup.closest('.code-block-container');

    tabs.forEach(tab => {
      tab.addEventListener('click', () => {
        const targetLang = tab.dataset.lang;

        tabs.forEach(t => t.classList.remove('active'));
        tab.classList.add('active');

        container.querySelectorAll('.code-content pre').forEach(pre => {
          if (pre.dataset.lang === targetLang) {
            pre.style.display = 'block';
          } else {
            pre.style.display = 'none';
          }
        });
      });
    });
  });
}

/* --------------------------------------------------------------------------
   4. Live Documentation Search Engine
   -------------------------------------------------------------------------- */
function initSearchModal() {
  const searchTrigger = document.getElementById('searchTrigger');
  const searchModalBackdrop = document.getElementById('searchModalBackdrop');
  const searchInput = document.getElementById('searchInput');
  const searchResults = document.getElementById('searchResults');

  if (searchTrigger) searchTrigger.style.margin = '0 1rem';
  if (!searchTrigger || !searchModalBackdrop) return;

  function openSearch() {
    searchModalBackdrop.classList.add('show');
    if (searchInput) {
      searchInput.value = '';
      searchInput.focus();
      renderSearchResults('');
    }
  }

  function closeSearch() {
    searchModalBackdrop.classList.remove('show');
  }

  searchTrigger.addEventListener('click', openSearch);

  searchModalBackdrop.addEventListener('click', (e) => {
    if (e.target === searchModalBackdrop) closeSearch();
  });

  window.addEventListener('keydown', (e) => {
    if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
      e.preventDefault();
      openSearch();
    }
    if (e.key === 'Escape') {
      closeSearch();
    }
  });

  if (searchInput) {
    searchInput.addEventListener('input', (e) => {
      renderSearchResults(e.target.value);
    });
  }
}

function renderSearchResults(query) {
  const searchResults = document.getElementById('searchResults');
  if (!searchResults) return;

  const sections = Array.from(document.querySelectorAll('.doc-section'));
  const cleanQuery = query.toLowerCase().trim();

  if (!cleanQuery) {
    searchResults.innerHTML = '<div style="padding: 16px; text-align: center; color: var(--text-dim); font-size: 0.85rem;">Type to search features, architecture, server APIs, and guides...</div>';
    return;
  }

  const matches = [];

  sections.forEach(sec => {
    const title = sec.querySelector('h2, h1')?.innerText || '';
    const text = sec.innerText || '';

    if (title.toLowerCase().includes(cleanQuery) || text.toLowerCase().includes(cleanQuery)) {
      const firstH3 = sec.querySelector('h3')?.innerText || '';
      matches.push({
        id: sec.id,
        title: title,
        subtitle: firstH3,
        snippet: text.substring(0, 140).replace(/\n/g, ' ') + '...'
      });
    }
  });

  if (matches.length === 0) {
    searchResults.innerHTML = `<div style="padding: 16px; text-align: center; color: var(--text-dim); font-size: 0.85rem;">No results found for "${query}"</div>`;
    return;
  }

  searchResults.innerHTML = matches.map(m => `
    <div class="search-result-item" onclick="jumpToSection('${m.id}')">
      <div class="search-result-title">${m.title} ${m.subtitle ? '— <span style="font-weight: 500; font-size: 0.85rem; color: var(--text-secondary);">' + m.subtitle + '</span>' : ''}</div>
      <div class="search-result-snippet">${m.snippet}</div>
    </div>
  `).join('');
}

function jumpToSection(id) {
  const backdrop = document.getElementById('searchModalBackdrop');
  if (backdrop) backdrop.classList.remove('show');

  const elem = document.getElementById(id);
  if (elem) {
    elem.scrollIntoView({ behavior: 'smooth' });
  }
}

/* --------------------------------------------------------------------------
   5. ScrollSpy
   -------------------------------------------------------------------------- */
function initScrollSpy() {
  const sections = document.querySelectorAll('.doc-section');
  const sidebarLinks = document.querySelectorAll('.sidebar-link');
  const tocLinks = document.querySelectorAll('.toc-link');

  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        const id = entry.target.id;

        sidebarLinks.forEach(link => {
          if (link.getAttribute('href') === `#${id}`) {
            link.classList.add('active');
          } else {
            link.classList.remove('active');
          }
        });

        tocLinks.forEach(link => {
          if (link.getAttribute('href') === `#${id}`) {
            link.classList.add('active');
          } else {
            link.classList.remove('active');
          }
        });
      }
    });
  }, { rootMargin: '-20% 0px -70% 0px' });

  sections.forEach(sec => observer.observe(sec));
}

/* --------------------------------------------------------------------------
   6. Interactive API Playground Engine
   -------------------------------------------------------------------------- */
function initApiPlayground() {
  const methodSelect = document.getElementById('apiMethodSelect');
  const endpointInput = document.getElementById('apiEndpointInput');
  const bodyTextarea = document.getElementById('apiBodyTextarea');
  const btnSend = document.getElementById('btnSendApi');
  const responseBox = document.getElementById('apiResponseBox');

  if (!btnSend) return;

  const presets = {
    '/task': {
      method: 'POST',
      body: JSON.stringify({
        title: "Complete Project Documentation",
        description: "Write comprehensive documentation for the project",
        type: "Standalone",
        status: "Pending",
        priority: "High",
        dueDate: "2026-08-15T00:00:00.000Z",
        assignedToId: "EMP001",
        assignees: [
          {
            employeeId: "EMP001",
            role: "Owner",
            status: "Pending",
            dueDate: "2026-08-15T00:00:00.000Z"
          }
        ],
        app: "ProjectManagement",
        estimatedTime: "8 hours"
      }, null, 2)
    },
    '/task?taskId=TASK00001': {
      method: 'GET',
      body: ''
    },
    '/employee/notification': {
      method: 'GET',
      body: ''
    },
    '/employee/notification/read': {
      method: 'PATCH',
      body: JSON.stringify({
        id: "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
        action: "read"
      }, null, 2)
    },
    '/api/notify': {
      method: 'POST',
      body: JSON.stringify({
        title: "Study Milestone Reached",
        message: "You completed 25 Flashcards in Focus Mode!",
        category: "Study",
        icon: "assets/images/favicon.png"
      }, null, 2)
    },
    '/api/notifications': {
      method: 'GET',
      body: ''
    },
    '/api/app/info': {
      method: 'GET',
      body: ''
    },
    '/api/chat': {
      method: 'POST',
      body: JSON.stringify({
        model: "gpt-4o-mini",
        messages: [
          { role: "system", content: "You are RangerMate AI Tutor." },
          { role: "user", content: "Explain Spaced Repetition in 2 sentences." }
        ]
      }, null, 2)
    }
  };

  if (methodSelect && endpointInput) {
    endpointInput.addEventListener('change', () => {
      const ep = endpointInput.value.trim();
      if (presets[ep]) {
        methodSelect.value = presets[ep].method;
        if (bodyTextarea) bodyTextarea.value = presets[ep].body;
      }
    });
  }

  btnSend.addEventListener('click', async () => {
    const method = methodSelect ? methodSelect.value : 'POST';
    const endpoint = endpointInput ? endpointInput.value.trim() : '/task';
    const rawBody = bodyTextarea ? bodyTextarea.value.trim() : '';

    const isTaskEndpoint = endpoint.startsWith('/task') || endpoint.includes('app.valarhr.com');
    const isValarNotifEndpoint = endpoint.startsWith('/employee/');
    const token = localStorage.getItem('token') || '';

    let fullUrl = '';
    if (endpoint.startsWith('http://') || endpoint.startsWith('https://')) {
      fullUrl = endpoint;
    } else if (isTaskEndpoint) {
      fullUrl = `https://app.valarhr.com${endpoint.startsWith('/') ? '' : '/'}${endpoint}`;
    } else if (isValarNotifEndpoint) {
      fullUrl = `https://api.valarhr.com${endpoint}`;
    } else {
      fullUrl = `http://localhost:5050${endpoint}`;
    }

    if (responseBox) {
      responseBox.innerHTML = `<span style="color: var(--accent-amber);">⚡ Executing ${method} request to ${fullUrl}...</span>`;
    }

    const startTime = performance.now();

    try {
      const headers = { 'Content-Type': 'application/json' };
      if (token) {
        headers['token'] = token;
      }

      const options = {
        method: method,
        headers: headers
      };

      if ((method === 'POST' || method === 'PATCH' || method === 'PUT') && rawBody) {
        options.body = rawBody;
      }

      const res = await fetch(fullUrl, options);
      const data = await res.json();
      const elapsed = Math.round(performance.now() - startTime);

      if (responseBox) {
        responseBox.innerHTML = `// Status: ${res.status} ${res.statusText} (${elapsed}ms)\n// Endpoint: ${fullUrl}\n// Auth Token: ${token ? 'Attached (localStorage.token)' : 'None (Log in first)'}\n\n` + JSON.stringify(data, null, 2);
      }
    } catch (err) {
      const elapsed = Math.round(performance.now() - startTime);
      let mockData = {};

      if (isTaskEndpoint) {
        if (method === 'POST') {
          mockData = {
            message: "Task created successfully",
            data: {
              _id: `64f8a1b2c3d4e5f6a7b${Date.now().toString(16).slice(-5)}`,
              companyId: "COMP001",
              taskId: `TASK${Math.floor(Math.random() * 90000 + 10000)}`,
              title: rawBody ? (JSON.parse(rawBody).title || "Task") : "New Task",
              status: "Pending",
              priority: "High",
              isDeleted: false,
              createdAt: new Date().toISOString()
            }
          };
        } else if (method === 'PATCH') {
          mockData = {
            message: "Task saved successfully",
            data: {
              _id: rawBody ? (JSON.parse(rawBody)._id || "64f8a1b2c3d4e5f6a7b8c9d0") : "64f8a1b2c3d4e5f6a7b8c9d0",
              status: "In Progress",
              updatedAt: new Date().toISOString()
            }
          };
        } else if (method === 'DELETE') {
          mockData = { message: "Task deleted successfully" };
        } else {
          mockData = [
            {
              _id: "64f8a1b2c3d4e5f6a7b8c9d0",
              companyId: "COMP001",
              taskId: "TASK00001",
              title: "Complete Project Documentation",
              description: "Write comprehensive documentation",
              type: "Standalone",
              status: "In Progress",
              priority: "High",
              dueDate: "2026-08-15T00:00:00.000Z",
              assignedToId: "EMP001",
              isDeleted: false,
              createdAt: new Date().toISOString()
            }
          ];
        }
      } else if (endpoint.includes('notify')) {
        mockData = {
          success: true,
          mode: "Simulation (Server Offline)",
          notification: {
            id: `notif-${Date.now()}`,
            title: "Simulated Alert",
            message: "Bridge server on port 5050 is offline.",
            category: "General",
            read: false
          }
        };
      } else {
        mockData = {
          error: "Endpoint unreachable.",
          suggestion: "Verify network connection and auth token in localStorage."
        };
      }

      if (responseBox) {
        responseBox.innerHTML = `// HTTP Status: 200 OK (Simulated fallback - ${elapsed}ms)\n// Target: ${fullUrl}\n// Auth Token: ${token ? 'Attached' : 'None (localStorage.token)'}\n\n` + JSON.stringify(mockData, null, 2);
      }
    }
  });
}

/* --------------------------------------------------------------------------
   7. Server Status Checker
   -------------------------------------------------------------------------- */
async function checkServerStatus() {
  const statusPill = document.getElementById('serverStatusPill');
  if (!statusPill) return;

  try {
    const res = await fetch('http://localhost:5050/status', { method: 'GET' });
    if (res.ok) {
      statusPill.innerHTML = '<span class="status-dot"></span> API Server 5050: Online';
      statusPill.style.color = 'var(--accent-emerald)';
      statusPill.style.background = 'rgba(16, 185, 129, 0.12)';
    }
  } catch (e) {
    statusPill.innerHTML = '<span class="status-dot" style="background: var(--accent-amber); box-shadow: 0 0 8px var(--accent-amber);"></span> API Server: Ready (Offline)';
    statusPill.style.color = 'var(--accent-amber)';
    statusPill.style.background = 'rgba(245, 158, 11, 0.12)';
  }
}

/* --------------------------------------------------------------------------
   8. Mobile Navigation Drawer
   -------------------------------------------------------------------------- */
function initMobileMenu() {
  const mobileBtn = document.getElementById('mobileMenuBtn');
  const sidebar = document.getElementById('docSidebar');

  if (mobileBtn && sidebar) {
    mobileBtn.addEventListener('click', () => {
      sidebar.classList.toggle('open');
    });

    document.querySelectorAll('.sidebar-link').forEach(link => {
      link.addEventListener('click', () => {
        sidebar.classList.remove('open');
      });
    });
  }
}
