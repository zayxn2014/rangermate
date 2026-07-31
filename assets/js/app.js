/* ==========================================================================
   RangerMate — Interactive Core Application Logic & Multi-Theme Engine
   ========================================================================== */

document.addEventListener('DOMContentLoaded', () => {
  // Initialize Lucide Icons
  if (typeof lucide !== 'undefined') {
    lucide.createIcons();
  }

  // --------------------------------------------------------------------------
  // 0. Theme Switcher Logic (Integrates with theme.css)
  // --------------------------------------------------------------------------
  const themeBtn = document.getElementById('theme-toggle-btn');
  const themeDropdown = document.getElementById('theme-dropdown-menu');
  const themeOptions = document.querySelectorAll('.theme-option');

  // Load stored theme or default to 'dark'
  const savedTheme = localStorage.getItem('rangermate_theme') || 'dark';
  setTheme(savedTheme);

  if (themeBtn && themeDropdown) {
    themeBtn.addEventListener('click', (e) => {
      e.stopPropagation();
      themeDropdown.classList.toggle('show');
    });

    document.addEventListener('click', (e) => {
      if (!themeDropdown.contains(e.target) && e.target !== themeBtn) {
        themeDropdown.classList.remove('show');
      }
    });
  }

  themeOptions.forEach(opt => {
    opt.addEventListener('click', () => {
      const selectedTheme = opt.getAttribute('data-theme-name');
      setTheme(selectedTheme);
      if (themeDropdown) themeDropdown.classList.remove('show');
    });
  });

  function setTheme(themeName) {
    document.documentElement.setAttribute('data-theme', themeName);
    localStorage.setItem('rangermate_theme', themeName);

    themeOptions.forEach(opt => {
      if (opt.getAttribute('data-theme-name') === themeName) {
        opt.classList.add('active');
      } else {
        opt.classList.remove('active');
      }
    });
  }

  // Navbar Scroll Effect
  const navbar = document.getElementById('navbar');
  window.addEventListener('scroll', () => {
    if (window.scrollY > 40) {
      if (navbar) navbar.classList.add('scrolled');
    } else {
      if (navbar) navbar.classList.remove('scrolled');
    }
  });

  // --------------------------------------------------------------------------
  // 1. Workbench Tab Switcher
  // --------------------------------------------------------------------------
  const tabs = document.querySelectorAll('.workbench-tab');
  const panels = document.querySelectorAll('.workbench-panel');

  tabs.forEach(tab => {
    tab.addEventListener('click', () => {
      tabs.forEach(t => t.classList.remove('active'));
      panels.forEach(p => p.classList.remove('active'));

      tab.classList.add('active');
      const targetPanelId = tab.getAttribute('data-target');
      const targetPanel = document.getElementById(targetPanelId);
      if (targetPanel) {
        targetPanel.classList.add('active');
      }
    });
  });

  // Direct trigger from Feature Cards
  const featureTriggers = document.querySelectorAll('[data-open-tab]');
  featureTriggers.forEach(trigger => {
    trigger.addEventListener('click', (e) => {
      e.preventDefault();
      const targetTabId = trigger.getAttribute('data-open-tab');
      const targetTabBtn = document.querySelector(`.workbench-tab[data-target="${targetTabId}"]`);
      if (targetTabBtn) {
        targetTabBtn.click();
        const workbenchSec = document.getElementById('workbench');
        if (workbenchSec) {
          workbenchSec.scrollIntoView({ behavior: 'smooth' });
        }
      }
    });
  });

  // --------------------------------------------------------------------------
  // 2. Pomodoro Focus Timer Logic
  // --------------------------------------------------------------------------
  let timerDuration = 25 * 60; // default 25 min
  let timeRemaining = timerDuration;
  let timerInterval = null;
  let isTimerRunning = false;

  const timerClock = document.getElementById('timer-clock');
  const timerStartBtn = document.getElementById('timer-start-btn');
  const timerResetBtn = document.getElementById('timer-reset-btn');
  const modeBtns = document.querySelectorAll('.mode-btn');

  function updateClockDisplay() {
    const minutes = Math.floor(timeRemaining / 60);
    const seconds = timeRemaining % 60;
    const formatted = `${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`;
    if (timerClock) timerClock.textContent = formatted;
  }

  function startTimer() {
    if (isTimerRunning) {
      // Pause
      clearInterval(timerInterval);
      isTimerRunning = false;
      if (timerStartBtn) {
        timerStartBtn.innerHTML = '<i data-lucide="play" class="w-4 h-4"></i> Resume';
        if (typeof lucide !== 'undefined') lucide.createIcons();
      }
    } else {
      // Start
      isTimerRunning = true;
      if (timerStartBtn) {
        timerStartBtn.innerHTML = '<i data-lucide="pause" class="w-4 h-4"></i> Pause';
        if (typeof lucide !== 'undefined') lucide.createIcons();
      }
      timerInterval = setInterval(() => {
        if (timeRemaining > 0) {
          timeRemaining--;
          updateClockDisplay();
        } else {
          clearInterval(timerInterval);
          isTimerRunning = false;
          playCompletionChime();
          alert('Focus Session Completed! Take a break.');
          if (timerStartBtn) {
            timerStartBtn.innerHTML = '<i data-lucide="play" class="w-4 h-4"></i> Start Focus';
            if (typeof lucide !== 'undefined') lucide.createIcons();
          }
        }
      }, 1000);
    }
  }

  function resetTimer() {
    clearInterval(timerInterval);
    isTimerRunning = false;
    timeRemaining = timerDuration;
    updateClockDisplay();
    if (timerStartBtn) {
      timerStartBtn.innerHTML = '<i data-lucide="play" class="w-4 h-4"></i> Start Focus';
      if (typeof lucide !== 'undefined') lucide.createIcons();
    }
  }

  if (timerStartBtn) timerStartBtn.addEventListener('click', startTimer);
  if (timerResetBtn) timerResetBtn.addEventListener('click', resetTimer);

  modeBtns.forEach(btn => {
    btn.addEventListener('click', () => {
      modeBtns.forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      const minutes = parseInt(btn.getAttribute('data-time'), 10) || 25;
      timerDuration = minutes * 60;
      resetTimer();
    });
  });

  // Audio Synthesizer for Chimes
  let audioCtx = null;
  function getAudioContext() {
    if (!audioCtx) {
      audioCtx = new (window.AudioContext || window.webkitAudioContext)();
    }
    return audioCtx;
  }

  function playCompletionChime() {
    try {
      const ctx = getAudioContext();
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = 'sine';
      osc.frequency.setValueAtTime(523.25, ctx.currentTime);
      osc.frequency.exponentialRampToValueAtTime(659.25, ctx.currentTime + 0.3);
      gain.gain.setValueAtTime(0.3, ctx.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.01, ctx.currentTime + 1.2);
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.start();
      osc.stop(ctx.currentTime + 1.2);
    } catch (e) {
      console.log('Audio chime unavailable', e);
    }
  }

  const soundChips = document.querySelectorAll('.sound-chip');
  soundChips.forEach(chip => {
    chip.addEventListener('click', () => {
      soundChips.forEach(c => c.classList.remove('active'));
      chip.classList.add('active');
    });
  });

  // --------------------------------------------------------------------------
  // 3. Flashcards Engine
  // --------------------------------------------------------------------------
  const flashcardDeck = [
    {
      category: "Computer Science",
      question: "What is the Time Complexity of QuickSort in the average case?",
      answer: "O(n log n). QuickSort partitions the array around a pivot element recursively."
    },
    {
      category: "Cell Biology",
      question: "What is the primary function of the Mitochondrion?",
      answer: "Synthesizing ATP (Adenosine Triphosphate) via cellular respiration, earning it the nickname 'powerhouse of the cell'."
    },
    {
      category: "Calculus",
      question: "What is the derivative of f(x) = ln(x)?",
      answer: "f'(x) = 1/x for all x > 0."
    },
    {
      category: "Organic Chemistry",
      question: "What defines an Sn2 Nucleophilic Substitution reaction?",
      answer: "A bimolecular reaction with concerted step mechanism resulting in complete inversion of stereochemical configuration."
    }
  ];

  let currentCardIdx = 0;
  const flashcardWrap = document.getElementById('flashcard-wrap');
  const cardCat = document.getElementById('card-category');
  const cardQ = document.getElementById('card-question');
  const cardA = document.getElementById('card-answer');
  const cardCount = document.getElementById('card-counter');
  const prevCardBtn = document.getElementById('prev-card-btn');
  const nextCardBtn = document.getElementById('next-card-btn');

  function renderFlashcard() {
    const card = flashcardDeck[currentCardIdx];
    if (cardCat) cardCat.textContent = card.category;
    if (cardQ) cardQ.textContent = card.question;
    if (cardA) cardA.textContent = card.answer;
    if (cardCount) cardCount.textContent = `${currentCardIdx + 1} / ${flashcardDeck.length}`;
    if (flashcardWrap) flashcardWrap.classList.remove('flipped');
  }

  if (flashcardWrap) {
    flashcardWrap.addEventListener('click', () => {
      flashcardWrap.classList.toggle('flipped');
    });
  }

  if (prevCardBtn) {
    prevCardBtn.addEventListener('click', (e) => {
      e.stopPropagation();
      currentCardIdx = (currentCardIdx - 1 + flashcardDeck.length) % flashcardDeck.length;
      renderFlashcard();
    });
  }

  if (nextCardBtn) {
    nextCardBtn.addEventListener('click', (e) => {
      e.stopPropagation();
      currentCardIdx = (currentCardIdx + 1) % flashcardDeck.length;
      renderFlashcard();
    });
  }

  renderFlashcard();

  // --------------------------------------------------------------------------
  // 4. AI Study Assistant Chat
  // --------------------------------------------------------------------------
  const chatHistory = document.getElementById('chat-history');
  const chatInput = document.getElementById('chat-input');
  const chatSendBtn = document.getElementById('chat-send-btn');

  const aiResponses = [
    "Great question! Focus on breaking down the topic into core principles, practicing active recall, and testing yourself using flashcards.",
    "I've generated a 3-step study outline for this: 1) Review key definitions, 2) Solve 3 practice problems, 3) Explain the concept back out loud.",
    "That concept involves 3 main components: inputs, transformation rules, and resulting outputs. Would you like me to generate a 5-question quiz on this?",
    "Pro-tip from RangerMate: Schedule a 25-minute Pomodoro session now to master this chapter with 100% focused concentration!"
  ];

  function sendChatMessage() {
    const msgText = chatInput.value.trim();
    if (!msgText) return;

    const userMsg = document.createElement('div');
    userMsg.className = 'chat-msg user';
    userMsg.innerHTML = `
      <div class="chat-avatar">You</div>
      <div class="chat-bubble">${escapeHtml(msgText)}</div>
    `;
    if (chatHistory) {
      chatHistory.appendChild(userMsg);
      chatInput.value = '';
      chatHistory.scrollTop = chatHistory.scrollHeight;
    }

    setTimeout(() => {
      const aiReplyText = aiResponses[Math.floor(Math.random() * aiResponses.length)];
      const aiMsg = document.createElement('div');
      aiMsg.className = 'chat-msg';
      aiMsg.innerHTML = `
        <div class="chat-avatar">AI</div>
        <div class="chat-bubble">${aiReplyText}</div>
      `;
      if (chatHistory) {
        chatHistory.appendChild(aiMsg);
        chatHistory.scrollTop = chatHistory.scrollHeight;
      }
    }, 600);
  }

  if (chatSendBtn) chatSendBtn.addEventListener('click', sendChatMessage);
  if (chatInput) {
    chatInput.addEventListener('keydown', (e) => {
      if (e.key === 'Enter') sendChatMessage();
    });
  }

  function escapeHtml(str) {
    return str.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  }

  // --------------------------------------------------------------------------
  // 5. To-Do Manager & Planner
  // --------------------------------------------------------------------------
  // --------------------------------------------------------------------------
  // 5. To-Do Manager & Planner (Powered by ValarHR Task API: api.valarhr.com/task/)
  // --------------------------------------------------------------------------
  let tasks = JSON.parse(localStorage.getItem('rangermate_tasks') || 'null') || [
    { _id: '1', taskId: 'TASK001', title: 'Complete Physics Chapter 4 Problem Set', priority: 'High', status: 'Pending' },
    { _id: '2', taskId: 'TASK002', title: 'Review Bio Flashcards (20 cards)', priority: 'Medium', status: 'Completed' },
    { _id: '3', taskId: 'TASK003', title: 'Draft Outline for Literature Essay', priority: 'Low', status: 'Pending' }
  ];

  const todoList = document.getElementById('todo-list');
  const todoInput = document.getElementById('todo-input');
  const todoPriority = document.getElementById('todo-priority');
  const todoAddBtn = document.getElementById('todo-add-btn');

  function saveTasksLocally() {
    localStorage.setItem('rangermate_tasks', JSON.stringify(tasks));
  }

  async function fetchRemoteTasks() {
    if (typeof ValarHRTaskAPI !== 'undefined') {
      try {
        const remoteTasks = await ValarHRTaskAPI.getTasks();
        if (Array.isArray(remoteTasks) && remoteTasks.length > 0) {
          tasks = remoteTasks;
          saveTasksLocally();
        }
      } catch (err) {
        console.warn('Error fetching tasks from ValarHR Task API:', err);
      }
    }
  }

  function renderTasks() {
    if (!todoList) return;
    todoList.innerHTML = '';

    tasks.forEach(task => {
      const taskId = task._id || task.taskId || task.id;
      const titleText = task.title || task.text || 'Untitled Task';
      const isDone = task.status === 'Completed' || task.done === true;
      const rawPri = (task.priority || 'medium').toString().toLowerCase();
      const normPri = rawPri.startsWith('h') ? 'high' : (rawPri.startsWith('l') ? 'low' : 'med');
      const badgeClass = normPri === 'high' ? 'badge-high' : (normPri === 'low' ? 'badge-low' : 'badge-med');

      const item = document.createElement('div');
      item.className = `todo-item ${isDone ? 'done' : ''}`;

      item.innerHTML = `
        <div style="display: flex; align-items: center; gap: 12px;">
          <input type="checkbox" ${isDone ? 'checked' : ''} data-id="${taskId}" class="todo-check" style="cursor: pointer;">
          <span>${escapeHtml(titleText)}</span>
        </div>
        <div style="display: flex; align-items: center; gap: 10px;">
          <span class="badge-priority ${badgeClass}">${normPri}</span>
          <button data-id="${taskId}" class="todo-del-btn" style="background:none; border:none; color:var(--text-dim); cursor:pointer;" title="Soft delete task">
            <i data-lucide="trash-2" class="w-4 h-4"></i>
          </button>
        </div>
      `;

      todoList.appendChild(item);
    });

    if (typeof lucide !== 'undefined') lucide.createIcons();

    document.querySelectorAll('.todo-check').forEach(chk => {
      chk.addEventListener('change', async (e) => {
        const id = e.target.getAttribute('data-id');
        const t = tasks.find(x => (x._id === id || x.taskId === id || String(x.id) === id));
        if (t) {
          const newStatus = e.target.checked ? 'Completed' : 'Pending';
          t.status = newStatus;
          t.done = e.target.checked;
          saveTasksLocally();
          renderTasks();

          if (typeof ValarHRTaskAPI !== 'undefined' && (t._id || t.taskId)) {
            try {
              await ValarHRTaskAPI.updateTask({
                _id: t._id || t.taskId,
                taskId: t.taskId,
                status: newStatus,
                completionNotes: newStatus === 'Completed' ? 'Completed in RangerMate' : 'Reopened in RangerMate'
              });
            } catch (err) {
              console.warn('Unable to sync task status with ValarHR Task API:', err);
            }
          }
        }
      });
    });

    document.querySelectorAll('.todo-del-btn').forEach(btn => {
      btn.addEventListener('click', async () => {
        const id = btn.getAttribute('data-id');
        const t = tasks.find(x => (x._id === id || x.taskId === id || String(x.id) === id));
        const targetTaskId = (t && t.taskId) ? t.taskId : id;

        tasks = tasks.filter(x => (x._id !== id && x.taskId !== id && String(x.id) !== id));
        saveTasksLocally();
        renderTasks();

        if (typeof ValarHRTaskAPI !== 'undefined' && targetTaskId) {
          try {
            await ValarHRTaskAPI.deleteTask(targetTaskId);
          } catch (err) {
            console.warn('Unable to soft delete task via ValarHR Task API:', err);
          }
        }
      });
    });
  }

  if (todoAddBtn) {
    todoAddBtn.addEventListener('click', async () => {
      const val = todoInput.value.trim();
      if (!val) return;

      const priorityVal = todoPriority ? todoPriority.value : 'med';
      const formattedPri = priorityVal === 'high' ? 'High' : (priorityVal === 'low' ? 'Low' : 'Medium');
      todoInput.value = '';

      const newLocalTask = {
        _id: 'temp_' + Date.now(),
        title: val,
        priority: formattedPri,
        status: 'Pending',
        type: 'Standalone',
        app: 'ProjectManagement'
      };

      tasks.unshift(newLocalTask);
      saveTasksLocally();
      renderTasks();

      if (typeof ValarHRTaskAPI !== 'undefined') {
        try {
          const res = await ValarHRTaskAPI.createTask({
            title: val,
            priority: formattedPri,
            status: 'Pending'
          });
          if (res && res.data) {
            // Replace local placeholder with server task object
            const idx = tasks.findIndex(x => x._id === newLocalTask._id);
            if (idx !== -1) {
              tasks[idx] = res.data;
              saveTasksLocally();
              renderTasks();
            }
          }
        } catch (err) {
          console.warn('Unable to post task to ValarHR Task API:', err);
        }
      }
    });
  }

  // Initial load
  fetchRemoteTasks().then(() => {
    renderTasks();
  });
  renderTasks();

  // --------------------------------------------------------------------------
  // 6. Interactive Quiz Engine
  // --------------------------------------------------------------------------
  const quizOptionBtns = document.querySelectorAll('.quiz-option-btn');
  const quizFeedback = document.getElementById('quiz-feedback');

  quizOptionBtns.forEach(btn => {
    btn.addEventListener('click', () => {
      quizOptionBtns.forEach(b => {
        b.style.borderColor = 'var(--border-glass)';
        b.style.background = 'rgba(255, 255, 255, 0.03)';
      });

      const isCorrect = btn.getAttribute('data-correct') === 'true';
      if (isCorrect) {
        btn.style.borderColor = 'var(--accent-emerald)';
        btn.style.background = 'rgba(16, 185, 129, 0.15)';
        if (quizFeedback) {
          quizFeedback.innerHTML = '✨ <strong>Correct!</strong> Mitosis produces 2 genetically identical diploid daughter cells.';
          quizFeedback.style.color = 'var(--accent-emerald)';
        }
      } else {
        btn.style.borderColor = 'var(--accent-rose)';
        btn.style.background = 'rgba(244, 63, 94, 0.15)';
        if (quizFeedback) {
          quizFeedback.innerHTML = '❌ <strong>Incorrect.</strong> Remember: Meiosis creates 4 haploid cells, while Mitosis creates 2 diploid cells.';
          quizFeedback.style.color = 'var(--accent-rose)';
        }
      }
    });
  });

  // --------------------------------------------------------------------------
  // 7. Device Showcase Switcher
  // --------------------------------------------------------------------------
  const deviceBtns = document.querySelectorAll('.device-btn');
  const screenContainer = document.getElementById('screen-container');

  deviceBtns.forEach(btn => {
    btn.addEventListener('click', () => {
      deviceBtns.forEach(b => b.classList.remove('active'));
      btn.classList.add('active');

      const mode = btn.getAttribute('data-device');
      if (screenContainer) {
        screenContainer.className = `screen-container ${mode}`;
      }
    });
  });

  // --------------------------------------------------------------------------
  // 8. FAQ Accordion
  // --------------------------------------------------------------------------
  const faqQuestions = document.querySelectorAll('.faq-question');
  faqQuestions.forEach(q => {
    q.addEventListener('click', () => {
      const parent = q.parentElement;
      const isOpen = parent.classList.contains('open');

      document.querySelectorAll('.faq-item').forEach(item => item.classList.remove('open'));

      if (!isOpen) {
        parent.classList.add('open');
      }
    });
  });

  // --------------------------------------------------------------------------
  // 9. Modals Handler
  // --------------------------------------------------------------------------
  const loginModal = document.getElementById('login-modal');
  const openLoginBtns = document.querySelectorAll('.open-login-modal');
  const closeLoginBtns = document.querySelectorAll('.close-login-modal');

  openLoginBtns.forEach(btn => {
    btn.addEventListener('click', (e) => {
      e.preventDefault();
      if (loginModal) loginModal.classList.add('active');
    });
  });

  closeLoginBtns.forEach(btn => {
    btn.addEventListener('click', () => {
      if (loginModal) loginModal.classList.remove('active');
    });
  });

  if (loginModal) {
    loginModal.addEventListener('click', (e) => {
      if (e.target === loginModal) loginModal.classList.remove('active');
    });
  }
});
