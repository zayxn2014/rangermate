/**
 * ValarHR Task API Client & RangerMate Task Integration
 * ----------------------------------------------------
 * Endpoint: https://api.valarhr.com/task/
 * Authenticates directly using JWT/Token stored in localStorage ("token")
 * Features offline fallback to localStorage ("rangermate_tasks")
 */

(function(window) {
  'use strict';

  const API_BASE_URL = 'https://api.valarhr.com/task';
  const LOGIN_URL = 'https://api.valarhr.com/user/login';
  let isAuthenticating = null;

  async function ensureAuthToken(forceRefresh = false) {
    let token = localStorage.getItem('token');
    if (token && !forceRefresh) {
      return token;
    }
    if (isAuthenticating) {
      return await isAuthenticating;
    }
    isAuthenticating = (async () => {
      try {
        const res = await fetch(LOGIN_URL, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            email: 'y.mohdriaz@gmail.com',
            password: 'zayanfahad'
          })
        });
        if (res.ok) {
          const data = await res.json();
          if (data && data.token) {
            localStorage.setItem('token', data.token);
            return data.token;
          }
        }
      } catch (e) {
        console.warn('Auto-authentication failed:', e);
      } finally {
        isAuthenticating = null;
      }
      return localStorage.getItem('token') || '';
    })();

    return await isAuthenticating;
  }

  // Helper to obtain headers with token as 'token'
  async function getAuthHeaders(forceRefresh = false) {
    const token = await ensureAuthToken(forceRefresh);
    const headers = {
      'Content-Type': 'application/json'
    };
    if (token) {
      headers['token'] = token;
    }
    return headers;
  }

  // Local storage helpers
  function getLocalTasks() {
    try {
      const rmTasks = JSON.parse(localStorage.getItem('rangermate_tasks') || '[]');
      if (Array.isArray(rmTasks) && rmTasks.length > 0) return rmTasks;
      const tasks = JSON.parse(localStorage.getItem('tasks') || '[]');
      if (Array.isArray(tasks) && tasks.length > 0) return tasks;
      return [];
    } catch (e) {
      return [];
    }
  }

  function saveLocalTasks(tasks) {
    try {
      if (Array.isArray(tasks) && tasks.length > 0) {
        localStorage.setItem('rangermate_tasks', JSON.stringify(tasks));
      }
    } catch (e) {
      console.warn('Unable to write tasks to localStorage', e);
    }
  }

  const ValarHRTaskAPI = {
    baseUrl: API_BASE_URL,

    /**
     * POST /task - Create a new task
     * @param {Object} taskData
     */
    async createTask(taskData) {
      const payload = {
        title: taskData.title || taskData.text || 'Untitled Task',
        description: taskData.description || '',
        type: taskData.type || 'Standalone',
        status: taskData.status || (taskData.done ? 'Completed' : 'Pending'),
        priority: taskData.priority ? (taskData.priority.charAt(0).toUpperCase() + taskData.priority.slice(1)) : 'High',
        dueDate: taskData.dueDate || new Date().toISOString(),
        assignedToId: taskData.assignedToId || 'EMP001',
        assignees: taskData.assignees || [
          {
            employeeId: taskData.assignedToId || 'EMP001',
            role: 'Owner',
            status: taskData.status || 'Pending',
            dueDate: taskData.dueDate || new Date().toISOString()
          }
        ],
        app: taskData.app || 'ProjectManagement',
        estimatedTime: taskData.estimatedTime || '1 hour'
      };

      try {
        let headers = await getAuthHeaders();
        let res = await fetch(`${API_BASE_URL}/`, {
          method: 'POST',
          headers: headers,
          body: JSON.stringify(payload)
        });

        if (res.status === 401) {
          console.warn('401 Unauthorized on createTask, refreshing token and retrying...');
          headers = await getAuthHeaders(true);
          res = await fetch(`${API_BASE_URL}/`, {
            method: 'POST',
            headers: headers,
            body: JSON.stringify(payload)
          });
        }

        if (res.ok) {
          const json = await res.json();
          // API Server reachable & success: Return response without storing in local cache
          return json;
        } else {
          const errData = await res.json().catch(() => ({}));
          console.warn('API Task create non-2xx response:', res.status, errData);
          throw new Error(errData.message || `HTTP ${res.status}: Failed to create task`);
        }
      } catch (err) {
        console.warn('API server unreachable on createTask, storing in local cache:', err);
        const localTask = {
          _id: 'local_' + Date.now(),
          taskId: 'TASK_' + Math.floor(Math.random() * 90000 + 10000),
          ...payload,
          createdAt: new Date().toISOString()
        };
        const current = getLocalTasks();
        current.unshift(localTask);
        saveLocalTasks(current);
        return { message: 'Task saved locally (offline mode)', data: localTask, isOffline: true };
      }
    },

    /**
     * PATCH /task - Update an existing task
     * @param {Object} updateData ({ _id, title, status, completionNotes, etc. })
     */
    async updateTask(updateData) {
      if (!updateData || (!updateData._id && !updateData.taskId)) {
        throw new Error('Task _id or taskId is required for update');
      }

      try {
        let headers = await getAuthHeaders();
        let res = await fetch(`${API_BASE_URL}/`, {
          method: 'PATCH',
          headers: headers,
          body: JSON.stringify(updateData)
        });

        if (res.status === 401) {
          console.warn('401 Unauthorized on updateTask, refreshing token and retrying...');
          headers = await getAuthHeaders(true);
          res = await fetch(`${API_BASE_URL}/`, {
            method: 'PATCH',
            headers: headers,
            body: JSON.stringify(updateData)
          });
        }

        if (res.ok) {
          const json = await res.json();
          // API Server reachable & success: Return response without storing in local cache
          return json;
        } else {
          const errData = await res.json().catch(() => ({}));
          throw new Error(errData.message || `HTTP ${res.status}: Task not found for update`);
        }
      } catch (err) {
        console.warn('API server unreachable on updateTask, updating in local cache:', err);
        const current = getLocalTasks();
        const idx = current.findIndex(t => t._id === updateData._id || t.taskId === updateData.taskId || t.id === updateData.id);
        if (idx !== -1) {
          current[idx] = { ...current[idx], ...updateData };
          saveLocalTasks(current);
          return { message: 'Task updated locally (offline mode)', data: current[idx], isOffline: true };
        }
        throw err;
      }
    },

    /**
     * GET /task - Get all tasks with optional filters
     * @param {Object} queryParams ({ taskId, status, assignedToId, tableName, filterName })
     */
    async getTasks(queryParams = {}) {
      const params = new URLSearchParams();
      Object.keys(queryParams).forEach(key => {
        if (queryParams[key] !== undefined && queryParams[key] !== null && queryParams[key] !== '') {
          params.append(key, queryParams[key]);
        }
      });

      const queryString = params.toString() ? `?${params.toString()}` : '/';
      const url = `${API_BASE_URL}${queryString.startsWith('/') ? queryString : '/' + queryString}`;

      try {
        let headers = await getAuthHeaders();
        let res = await fetch(url, {
          method: 'GET',
          headers: headers
        });

        if (res.status === 401) {
          console.warn('401 Unauthorized on getTasks, refreshing token and retrying...');
          headers = await getAuthHeaders(true);
          res = await fetch(url, {
            method: 'GET',
            headers: headers
          });
        }

        if (res.ok) {
          const json = await res.json();
          let taskList = [];
          if (Array.isArray(json)) {
            taskList = json;
          } else if (json && json.task) {
            taskList = [json.task];
          } else if (json && Array.isArray(json.data)) {
            taskList = json.data;
          }
          // API Server reachable & success: Return tasks list directly without storing in local cache
          return taskList;
        } else {
          console.warn('GET /task non-2xx response, using local cache:', res.status);
          return getLocalTasks();
        }
      } catch (err) {
        console.warn('API server unreachable on getTasks, using local cache:', err);
        return getLocalTasks();
      }
    },

    /**
     * GET /task?taskId={id} - Get single task details
     * @param {string} taskId
     */
    async getTaskById(taskId) {
      if (!taskId) throw new Error('taskId parameter is required');
      const url = `${API_BASE_URL}/?taskId=${encodeURIComponent(taskId)}`;

      try {
        let headers = await getAuthHeaders();
        let res = await fetch(url, {
          method: 'GET',
          headers: headers
        });

        if (res.status === 401) {
          console.warn('401 Unauthorized on getTaskById, refreshing token and retrying...');
          headers = await getAuthHeaders(true);
          res = await fetch(url, {
            method: 'GET',
            headers: headers
          });
        }

        if (res.ok) {
          return await res.json();
        } else {
          const errData = await res.json().catch(() => ({}));
          throw new Error(errData.message || 'Task not found for this taskId');
        }
      } catch (err) {
        console.warn('API server unreachable on getTaskById, reading local cache:', err);
        const local = getLocalTasks().find(t => t.taskId === taskId || t._id === taskId);
        if (local) return { task: local };
        throw err;
      }
    },

    /**
     * DELETE /task?taskId={id} - Soft delete task
     * @param {string} taskId
     */
    async deleteTask(taskId) {
      if (!taskId) throw new Error('TaskId is required for deletion');
      const url = `${API_BASE_URL}/?taskId=${encodeURIComponent(taskId)}`;

      try {
        let headers = await getAuthHeaders();
        let res = await fetch(url, {
          method: 'DELETE',
          headers: headers
        });

        if (res.status === 401) {
          console.warn('401 Unauthorized on deleteTask, refreshing token and retrying...');
          headers = await getAuthHeaders(true);
          res = await fetch(url, {
            method: 'DELETE',
            headers: headers
          });
        }

        if (res.ok) {
          const json = await res.json();
          // API Server reachable & success: Return response without modifying local cache
          return json;
        } else {
          const errData = await res.json().catch(() => ({}));
          throw new Error(errData.message || `HTTP ${res.status}: Task not found for deletion`);
        }
      } catch (err) {
        console.warn('API server unreachable on deleteTask, deleting from local cache:', err);
        const current = getLocalTasks().filter(t => t.taskId !== taskId && t._id !== taskId && t.id !== taskId);
        saveLocalTasks(current);
        return { message: 'Task deleted locally (offline mode)', isOffline: true };
      }
    }
  };

  // Expose to window scope
  window.ValarHRTaskAPI = ValarHRTaskAPI;

})(typeof window !== 'undefined' ? window : this);
