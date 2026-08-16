/**
 * RangerMate Unified Database Client Library (RangerDB)
 * ----------------------------------------------------
 * Connects frontend features (Tasks, Notes, Flashcards, Quizzes, Planner, Settings)
 * directly to the central Node.js REST API with offline localStorage sync fallback.
 */

(function(global) {
  const RangerDB = {
    apiBase: 'http://localhost:5060',

    async getApiBase() {
      if (global.window && window.location.origin.includes('http')) {
        try {
          const res = await fetch(`${window.location.origin}/api/settings`);
          if (res.ok) {
            this.apiBase = window.location.origin;
            return this.apiBase;
          }
        } catch (e) {}
      }
      const candidateHosts = [
        'http://127.0.0.1:5060', 'http://localhost:5060',
        'http://127.0.0.1:5061', 'http://localhost:5061',
        'http://127.0.0.1:3000', 'http://localhost:3000'
      ];
      for (const host of candidateHosts) {
        try {
          const res = await fetch(`${host}/api/settings`);
          if (res.ok) {
            this.apiBase = host;
            return host;
          }
        } catch (e) {}
      }
      return this.apiBase;
    },

    // Generic Fetch
    async get(endpoint, localFallbackKey = null) {
      try {
        const base = await this.getApiBase();
        const res = await fetch(`${base}${endpoint}`);
        if (res.ok) {
          const data = await res.json();
          if (localFallbackKey && data.data) {
            localStorage.setItem(localFallbackKey, JSON.stringify(data.data));
          }
          return data;
        }
      } catch (err) {
        console.warn(`[RangerDB] Server offline or fetch failed for ${endpoint}:`, err.message);
      }

      if (localFallbackKey) {
        const local = localStorage.getItem(localFallbackKey);
        if (local) {
          try {
            return { success: true, data: JSON.parse(local), offline: true };
          } catch (e) {}
        }
      }
      return { success: false, data: null, offline: true };
    },

    // Generic Save
    async post(endpoint, payload, localFallbackKey = null) {
      if (localFallbackKey) {
        localStorage.setItem(localFallbackKey, JSON.stringify(payload));
      }
      try {
        const base = await this.getApiBase();
        const res = await fetch(`${base}${endpoint}`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload)
        });
        if (res.ok) {
          return await res.json();
        }
      } catch (err) {
        console.warn(`[RangerDB] Server offline or post failed for ${endpoint}:`, err.message);
      }
      return { success: true, message: "Saved locally (offline mode).", data: payload, offline: true };
    },

    // Convenience API Methods
    tasks: {
      getAll: () => RangerDB.get('/api/tasks', 'rangermate_tasks'),
      saveAll: (tasks) => RangerDB.post('/api/tasks', { tasks }, 'rangermate_tasks')
    },
    notes: {
      getAll: () => RangerDB.get('/api/notes', 'rangermate_notes'),
      saveAll: (notes) => RangerDB.post('/api/notes', { notes }, 'rangermate_notes')
    },
    flashcards: {
      getAll: () => RangerDB.get('/api/flashcards', 'rangermate_flashcards'),
      saveAll: (decks) => RangerDB.post('/api/flashcards', { decks }, 'rangermate_flashcards')
    },
    quizzes: {
      getAll: () => RangerDB.get('/api/quizzes', 'rangermate_quizzes'),
      saveAll: (quizzes) => RangerDB.post('/api/quizzes', { quizzes }, 'rangermate_quizzes')
    },
    studyPlanner: {
      getAll: () => RangerDB.get('/api/study-planner', 'rangermate_planner'),
      saveAll: (events) => RangerDB.post('/api/study-planner', { events }, 'rangermate_planner')
    },
    pomodoro: {
      getStats: () => RangerDB.get('/api/pomodoro', 'rangermate_pomodoro'),
      logSession: (session) => RangerDB.post('/api/pomodoro', session, 'rangermate_pomodoro')
    },
    progress: {
      get: () => RangerDB.get('/api/progress', 'rangermate_progress'),
      update: (data) => RangerDB.post('/api/progress', data, 'rangermate_progress')
    },
    settings: {
      get: () => RangerDB.get('/api/settings', 'rangermate_settings'),
      save: (settings) => RangerDB.post('/api/settings', settings, 'rangermate_settings')
    },
    exportFullDatabase: () => RangerDB.get('/api/database/export')
  };

  global.RangerDB = RangerDB;
})(typeof window !== 'undefined' ? window : this);
