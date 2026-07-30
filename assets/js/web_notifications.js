/**
 * RangerMate In-App Web Notification Bell Manager
 * ------------------------------------------------
 * Manages the Notification Bell drawer inside the HTML web application.
 * Connects to Python web_notif_server.py to render notifications with the RangerMate Logo.
 */

(function() {
  const SERVER_URL = 'http://localhost:5050/api/notifications';

  let localNotifications = JSON.parse(localStorage.getItem('rangermate_web_notifications')) || [];

  // Play subtle in-app chime sound when a new notification arrives
  function playInAppChime() {
    try {
      const audioCtx = new (window.AudioContext || window.webkitAudioContext)();
      const osc = audioCtx.createOscillator();
      const gain = audioCtx.createGain();
      osc.type = 'sine';
      osc.frequency.setValueAtTime(587.33, audioCtx.currentTime); // D5
      osc.frequency.exponentialRampToValueAtTime(880, audioCtx.currentTime + 0.15); // A5
      gain.gain.setValueAtTime(0.15, audioCtx.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + 0.3);
      osc.connect(gain);
      gain.connect(audioCtx.destination);
      osc.start();
      osc.stop(audioCtx.currentTime + 0.3);
    } catch(e) {}
  }

  // Fetch live notifications from Python backend server
  function fetchNotifications() {
    fetch(SERVER_URL)
      .then(res => res.json())
      .then(data => {
        if (data.success && Array.isArray(data.notifications)) {
          const previousCount = localNotifications.filter(n => !n.read).length;
          localNotifications = data.notifications;
          localStorage.setItem('rangermate_web_notifications', JSON.stringify(localNotifications));
          renderBellNotifications();

          const currentCount = localNotifications.filter(n => !n.read).length;
          if (currentCount > previousCount) {
            playInAppChime();
          }
        }
      })
      .catch(err => {
        // Fallback to local storage if Python server is offline
        renderBellNotifications();
      });
  }

  // Render items inside the Notification Bell Drawer
  function renderBellNotifications() {
    const list = document.getElementById('notificationList');
    const badge = document.getElementById('badge');
    if (!list) return;

    const unreadCount = localNotifications.filter(n => !n.read).length;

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
          <span>All caught up! Your study reminders will appear here.</span>
        </div>
      `;
      return;
    }

    list.innerHTML = localNotifications.map(n => {
      const isUnread = !n.read;
      const faviconPath = n.icon && !n.icon.includes('logo.png') ? n.icon : 'assets/images/favicon.png';
      const category = n.category || 'General';
      const categoryColor = 
        category === 'Pomodoro' ? '#00cec9' :
        category === 'Task' ? '#ff7675' :
        category === 'Study' ? '#6c5ce7' : '#a29bfe';

      return `
        <div class="web-notif-card ${isUnread ? 'unread' : ''}" onclick="window.markNotifAsRead('${n.id}')">
          <div class="web-notif-logo-wrapper">
            <img src="${faviconPath}" alt="RangerMate Favicon" class="web-notif-logo" onerror="this.src='assets/images/favicon.png'">
          </div>
          <div class="web-notif-content">
            <div class="web-notif-top">
              <span class="web-notif-title">${n.title}</span>
              <span class="web-notif-cat" style="background: ${categoryColor}22; color: ${categoryColor}; border: 1px solid ${categoryColor}44;">${category}</span>
            </div>
            <p class="web-notif-msg">${n.message}</p>
            <span class="web-notif-time">⏰ ${n.time || 'Just now'}</span>
          </div>
          ${isUnread ? '<div class="web-notif-unread-dot"></div>' : ''}
        </div>
      `;
    }).join('');
  }

  // Mark a single notification as read
  window.markNotifAsRead = function(id) {
    const notif = localNotifications.find(n => n.id === id);
    if (notif) {
      notif.read = true;
      localStorage.setItem('rangermate_web_notifications', JSON.stringify(localNotifications));
      renderBellNotifications();
    }
  };

  // Mark all as read
  window.markAllNotificationsRead = function() {
    localNotifications.forEach(n => n.read = true);
    localStorage.setItem('rangermate_web_notifications', JSON.stringify(localNotifications));
    renderBellNotifications();

    fetch('http://localhost:5050/api/notifications/read-all', { method: 'POST' }).catch(()=>{});
  };

  // Clear all notifications
  window.clearAllNotifications = function() {
    localNotifications = [];
    localStorage.setItem('rangermate_web_notifications', JSON.stringify(localNotifications));
    renderBellNotifications();

    fetch('http://localhost:5050/api/notifications/clear', { method: 'POST' }).catch(()=>{});
  };

  // Add a new notification manually from HTML/JS
  window.addInAppNotification = function(title, message, category = 'General') {
    const newNotif = {
      id: 'notif-' + Date.now(),
      title: title || 'RangerMate Alert',
      message: message || '',
      time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      read: false,
      category: category,
      icon: 'assets/images/favicon.png'
    };

    localNotifications.unshift(newNotif);
    if (localNotifications.length > 50) localNotifications.pop();
    localStorage.setItem('rangermate_web_notifications', JSON.stringify(localNotifications));
    renderBellNotifications();
    playInAppChime();

    // Also push to Python server
    fetch('http://localhost:5050/api/notify', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(newNotif)
    }).catch(()=>{});
  };

  // Attach event listeners when DOM is loaded
  document.addEventListener('DOMContentLoaded', () => {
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

    // Initial fetch & start live polling every 3 seconds
    fetchNotifications();
    setInterval(fetchNotifications, 3000);
  });

  // Listen for iframe postMessages
  window.addEventListener('message', (event) => {
    if (event.data && event.data.type === 'notify' && event.data.message) {
      window.addInAppNotification('RangerMate Alert', event.data.message, event.data.category || 'General');
    }
  });

})();
