/**
 * RangerMate In-App Web Notification Bell Manager
 * ------------------------------------------------
 * Connects directly to ValarHR Employee Notification API (https://api.valarhr.com/employee/notification)
 * Manages notification drawer, unread badges, read/clear actions, and audio chime.
 */

(function () {
  const API_BASE_URL = 'https://api.valarhr.com/employee/notification';

  let localNotifications = JSON.parse(localStorage.getItem('rangermate_web_notifications')) || [];

  // Inject CSS styles for notification drawer cards & elements
  function injectNotificationStyles() {
    if (document.getElementById('web-notif-styles')) return;
    const style = document.createElement('style');
    style.id = 'web-notif-styles';
    style.textContent = `
      .web-notif-card {
        position: relative;
        display: flex;
        align-items: flex-start;
        gap: 12px;
        padding: 12px;
        background: var(--bg-input, #0f172a);
        border: 1px solid var(--border-color, #334155);
        border-radius: 12px;
        cursor: pointer;
        transition: all 0.2s ease;
      }
      .web-notif-card:hover {
        background: var(--bg-card-hover, #1e293b);
        border-color: #475569;
      }
      .web-notif-card.unread {
        border-left: 3px solid #6366f1;
        background: rgba(99, 102, 241, 0.05);
      }
      .web-notif-logo-wrapper {
        width: 32px;
        height: 32px;
        background: rgba(99, 102, 241, 0.15);
        border-radius: 8px;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
      }
      .web-notif-logo {
        width: 20px;
        height: 20px;
        object-fit: contain;
      }
      .web-notif-content {
        flex: 1;
        min-width: 0;
        padding-right: 18px;
      }
      .web-notif-top {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        margin-bottom: 4px;
      }
      .web-notif-title {
        font-weight: 600;
        font-size: 13px;
        color: #f8fafc;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
      }
      .web-notif-cat {
        font-size: 10px;
        font-weight: 600;
        padding: 2px 6px;
        border-radius: 6px;
        flex-shrink: 0;
        text-transform: uppercase;
        letter-spacing: 0.3px;
      }
      .web-notif-msg {
        font-size: 12px;
        color: #94a3b8;
        line-height: 1.4;
        margin: 0 0 6px 0;
        word-break: break-word;
      }
      .web-notif-time {
        font-size: 11px;
        color: #64748b;
        display: flex;
        align-items: center;
        gap: 4px;
      }
      .web-notif-del-btn {
        position: absolute;
        top: 10px;
        right: 10px;
        background: transparent;
        border: none;
        color: #64748b;
        font-size: 12px;
        cursor: pointer;
        padding: 2px 4px;
        border-radius: 4px;
        opacity: 0.6;
        transition: all 0.15s ease;
      }
      .web-notif-card:hover .web-notif-del-btn {
        opacity: 1;
      }
      .web-notif-del-btn:hover {
        color: #ef4444;
        background: rgba(239, 68, 68, 0.1);
      }
      .web-notif-unread-dot {
        position: absolute;
        bottom: 12px;
        right: 12px;
        width: 8px;
        height: 8px;
        background: #6366f1;
        border-radius: 50%;
        box-shadow: 0 0 8px #6366f1;
      }
      .notif-empty-state {
        text-align: center;
        padding: 36px 16px;
        color: #64748b;
      }
      .notif-empty-state p {
        font-weight: 600;
        font-size: 14px;
        color: #94a3b8;
        margin: 0 0 4px 0;
      }
      .notif-empty-state span {
        font-size: 12px;
      }
    `;
    document.head.appendChild(style);
  }

  // Play subtle audio chime when new notification arrives
  function playInAppChime() {
    try {
      const audioCtx = new (window.AudioContext || window.webkitAudioContext)();
      const osc = audioCtx.createOscillator();
      const gain = audioCtx.createGain();
      osc.type = 'sine';
      osc.frequency.setValueAtTime(587.33, audioCtx.currentTime);
      osc.frequency.exponentialRampToValueAtTime(880, audioCtx.currentTime + 0.15);
      gain.gain.setValueAtTime(0.15, audioCtx.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + 0.3);
      osc.connect(gain);
      gain.connect(audioCtx.destination);
      osc.start();
      osc.stop(audioCtx.currentTime + 0.3);
    } catch (e) { }
  }

  // Derive dynamic category tag from route or title
  function deriveCategory(route, title) {
    if (!route && !title) return 'General';
    const r = (route || '').toLowerCase();
    const t = (title || '').toLowerCase();
    if (r.includes('leave') || t.includes('leave')) return 'Leave';
    if (r.includes('task') || t.includes('task')) return 'Task';
    if (r.includes('study') || t.includes('study') || t.includes('card')) return 'Study';
    if (r.includes('pomo') || t.includes('pomo') || t.includes('focus')) return 'Pomodoro';
    if (r.includes('ess') || t.includes('payroll') || t.includes('salary')) return 'HR';
    return 'General';
  }

  // Format ISO timestamp or date string into readable relative time
  function formatDate(dateStr) {
    if (!dateStr) return 'Just now';
    try {
      const date = new Date(dateStr);
      if (isNaN(date.getTime())) return dateStr;

      const now = new Date();
      const diffSec = Math.floor((now - date) / 1000);

      if (diffSec < 60 && diffSec >= 0) return 'Just now';
      if (diffSec < 3600 && diffSec >= 0) return `${Math.floor(diffSec / 60)}m ago`;
      if (diffSec < 86400 && diffSec >= 0) return `${Math.floor(diffSec / 3600)}h ago`;

      return date.toLocaleDateString(undefined, { month: 'short', day: 'numeric' }) +
        ' ' + date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    } catch (e) {
      return dateStr;
    }
  }

  // Helper to obtain headers with token as 'token'
  function getAuthHeaders() {
    const token = localStorage.getItem('token') || '';
    const headers = {
      'Content-Type': 'application/json'
    };
    if (token) {
      headers['token'] = token;
    }
    return headers;
  }

  /**
   * Fetch user notifications from GET /employee/notification
   * Supports query params: limit (number), isRead (boolean)
   */
  window.fetchNotifications = function (queryParams = {}) {
    let url = API_BASE_URL;
    const query = new URLSearchParams();
    if (queryParams.limit) query.append('limit', queryParams.limit);
    if (queryParams.isRead !== undefined) query.append('isRead', queryParams.isRead);
    const queryString = query.toString();
    if (queryString) url += '?' + queryString;

    return fetch(url, {
      method: 'GET',
      headers: getAuthHeaders()
    })
      .then(res => {
        if (!res.ok) {
          throw new Error(`HTTP error! status: ${res.status}`);
        }
        return res.json();
      })
      .then(data => {
        let rawList = [];
        if (Array.isArray(data)) {
          rawList = data;
        } else if (data && Array.isArray(data.data)) {
          rawList = data.data;
        }

        if (Array.isArray(rawList)) {
          const previousCount = localNotifications.filter(n => !n.isRead && !n.markAsRead && !n.read).length;

          localNotifications = rawList.map(item => ({
            id: item.id || 'notif-' + Math.random().toString(36).substr(2, 9),
            title: item.title || 'Notification',
            body: item.body || item.message || '',
            isRead: item.isRead !== undefined ? item.isRead : (item.read || false),
            markAsRead: item.markAsRead !== undefined ? item.markAsRead : false,
            date: item.date || item.time || new Date().toISOString(),
            route: item.route || '',
            routeURL: item.routeURL || '',
            category: item.category || deriveCategory(item.route, item.title),
            icon: item.icon || 'assets/images/favicon.png'
          }));

          localStorage.setItem('rangermate_web_notifications', JSON.stringify(localNotifications));
          renderBellNotifications();

          const currentCount = localNotifications.filter(n => !n.isRead && !n.markAsRead && !n.read).length;
          if (currentCount > previousCount) {
            playInAppChime();
          }
        }
        return localNotifications;
      })
      .catch(err => {
        // Render local storage cache if network request fails or api.valarhr.com is unavailable
        renderBellNotifications();
        return localNotifications;
      });
  };

  // Render items inside the Notification Bell Drawer
  function renderBellNotifications() {
    injectNotificationStyles();
    const list = document.getElementById('notificationList');
    const badge = document.getElementById('badge');
    if (!list) return;

    const unreadCount = localNotifications.filter(n => !(n.isRead || n.markAsRead || n.read)).length;

    // Update bell badge counter
    if (badge) {
      if (unreadCount > 0) {
        badge.classList.remove('hidden');
        badge.innerText = unreadCount > 99 ? '99+' : unreadCount;
      } else {
        badge.classList.add('hidden');
      }
    }

    if (!localNotifications.length) {
      list.innerHTML = `
        <div class="notif-empty-state">
          <p>No notifications yet</p>
          <span>All caught up! Your notifications will appear here.</span>
        </div>
      `;
      return;
    }

    list.innerHTML = localNotifications.map(n => {
      const isUnread = !(n.isRead || n.markAsRead || n.read);
      const faviconPath = n.icon && !n.icon.includes('logo.png') ? n.icon : 'assets/images/favicon.png';
      const category = n.category || deriveCategory(n.route, n.title);
      const categoryColor =
        category === 'Leave' ? '#e17055' :
          category === 'Pomodoro' ? '#00cec9' :
            category === 'Task' ? '#ff7675' :
              category === 'Study' ? '#6c5ce7' :
                category === 'HR' ? '#fdcb6e' : '#a29bfe';

      const navTarget = n.routeURL || n.route || '';

      return `
        <div class="web-notif-card ${isUnread ? 'unread' : ''}" onclick="window.handleNotificationClick('${n.id}', '${navTarget}')">
          <div class="web-notif-logo-wrapper">
            <img src="${faviconPath}" alt="Logo" class="web-notif-logo" onerror="this.src='assets/images/favicon.png'">
          </div>
          <div class="web-notif-content">
            <div class="web-notif-top">
              <span class="web-notif-title">${n.title}</span>
              <span class="web-notif-cat" style="background: ${categoryColor}22; color: ${categoryColor}; border: 1px solid ${categoryColor}44;">${category}</span>
            </div>
            <p class="web-notif-msg">${n.body || n.message || ''}</p>
            <span class="web-notif-time">⏰ ${formatDate(n.date)}</span>
          </div>
          <button class="web-notif-del-btn" title="Delete notification" onclick="event.stopPropagation(); window.deleteNotification('${n.id}')">
            <i class="fa-solid fa-xmark"></i>
          </button>
          ${isUnread ? '<div class="web-notif-unread-dot"></div>' : ''}
        </div>
      `;
    }).join('');
  }

  // Handle clicking a notification card
  window.handleNotificationClick = function (id, routeUrl) {
    window.markNotifAsRead(id);
    if (routeUrl && routeUrl !== '#') {
      if (typeof window.loadPage === 'function') {
        window.loadPage(routeUrl);
      } else if (routeUrl.startsWith('http') || routeUrl.startsWith('/')) {
        window.location.href = routeUrl;
      }
    }
  };

  /**
   * Mark single notification as read
   * Endpoint: PATCH /employee/notification/read with { id, action: "read" }
   */
  window.markNotifAsRead = function (id) {
    const notif = localNotifications.find(n => n.id === id);
    if (notif) {
      notif.isRead = true;
      notif.markAsRead = true;
      notif.read = true;
      localStorage.setItem('rangermate_web_notifications', JSON.stringify(localNotifications));
      renderBellNotifications();

      fetch(`${API_BASE_URL}/read`, {
        method: 'PATCH',
        headers: getAuthHeaders(),
        body: JSON.stringify({ id: id, action: 'read' })
      }).catch(err => {
        console.warn('Failed to update read status on server:', err);
      });
    }
  };

  /**
   * Mark all notifications as read
   * Endpoint: PATCH /employee/notification or PATCH /employee/notification/read with { action: "readAll" }
   */
  window.markAllNotificationsRead = function () {
    localNotifications.forEach(n => {
      n.isRead = true;
      n.markAsRead = true;
      n.read = true;
    });
    localStorage.setItem('rangermate_web_notifications', JSON.stringify(localNotifications));
    renderBellNotifications();

    fetch(API_BASE_URL, {
      method: 'PATCH',
      headers: getAuthHeaders()
    }).catch(() => {
      fetch(`${API_BASE_URL}/read`, {
        method: 'PATCH',
        headers: getAuthHeaders(),
        body: JSON.stringify({ action: 'readAll' })
      }).catch(err => {
        console.warn('Failed to mark all as read on server:', err);
      });
    });
  };

  /**
   * Delete single notification
   * Endpoint: DELETE /employee/notification with { notificationId: [id] }
   */
  window.deleteNotification = function (id) {
    localNotifications = localNotifications.filter(n => n.id !== id);
    localStorage.setItem('rangermate_web_notifications', JSON.stringify(localNotifications));
    renderBellNotifications();

    fetch(API_BASE_URL, {
      method: 'DELETE',
      headers: getAuthHeaders(),
      body: JSON.stringify({ notificationId: [id] })
    }).catch(() => {
      fetch(`${API_BASE_URL}/read`, {
        method: 'PATCH',
        headers: getAuthHeaders(),
        body: JSON.stringify({ id: id, action: 'clear' })
      }).catch(err => {
        console.warn('Failed to delete notification on server:', err);
      });
    });
  };

  /**
   * Clear all notifications
   * Endpoint: DELETE /employee/notification with { notificationId: [...] } or PATCH /read { action: "clearAll" }
   */
  window.clearAllNotifications = function () {
    const allIds = localNotifications.map(n => n.id);
    localNotifications = [];
    localStorage.setItem('rangermate_web_notifications', JSON.stringify(localNotifications));
    renderBellNotifications();

    if (allIds.length > 0) {
      fetch(API_BASE_URL, {
        method: 'DELETE',
        headers: getAuthHeaders(),
        body: JSON.stringify({ notificationId: allIds })
      }).catch(() => {
        fetch(`${API_BASE_URL}/read`, {
          method: 'PATCH',
          headers: getAuthHeaders(),
          body: JSON.stringify({ action: 'clearAll' })
        }).catch(err => {
          console.warn('Failed to clear all notifications on server:', err);
        });
      });
    }
  };

  // Add a new notification manually from HTML/JS
  window.addInAppNotification = function (title, message, category = 'General') {
    const newNotif = {
      id: 'notif-' + Date.now(),
      title: title || 'RangerMate Alert',
      body: message || '',
      date: new Date().toISOString(),
      isRead: false,
      markAsRead: false,
      read: false,
      category: category,
      icon: 'assets/images/favicon.png'
    };

    localNotifications.unshift(newNotif);
    if (localNotifications.length > 50) localNotifications.pop();
    localStorage.setItem('rangermate_web_notifications', JSON.stringify(localNotifications));
    renderBellNotifications();
    playInAppChime();
  };

  // Attach event listeners when DOM is loaded
  document.addEventListener('DOMContentLoaded', () => {
    injectNotificationStyles();

    const clearBtn = document.getElementById('clear-notifs-btn');
    if (clearBtn) {
      clearBtn.onclick = window.clearAllNotifications;
    }

    // Toggle Notification Drawer
    const bellBtn = document.getElementById('bell-btn');
    const notifOverlay = document.getElementById('notif-overlay');

    if (bellBtn && notifOverlay) {
      bellBtn.onclick = () => {
        notifOverlay.classList.toggle('open');
        window.markAllNotificationsRead();
      };

      notifOverlay.onclick = (e) => {
        if (e.target === notifOverlay) {
          notifOverlay.classList.remove('open');
        }
      };
    }

    // Initial fetch & start live polling every 30 seconds (only when tab is active)
    window.fetchNotifications();
    if (!window._notifPollInterval) {
      window._notifPollInterval = setInterval(() => {
        if (!document.hidden) {
          window.fetchNotifications();
        }
      }, 300000);
    }
  });

  // Listen for iframe postMessages
  window.addEventListener('message', (event) => {
    if (event.data && event.data.type === 'notify' && event.data.message) {
      window.addInAppNotification('RangerMate Alert', event.data.message, event.data.category || 'General');
    }
  });

})();

