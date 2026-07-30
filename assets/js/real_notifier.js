/**
 * RangerMate Real macOS Desktop Notification Helper for HTML/JS
 * -------------------------------------------------------------
 * Triggers real native macOS system notifications with sound via the Python bridge server.
 */

window.sendRealNotification = function(title, message, sound = 'Glass', subtitle = '') {
  fetch('http://localhost:5050/notify', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
      title: title || 'RangerMate',
      message: message || '',
      sound: sound || 'Glass',
      subtitle: subtitle || ''
    })
  })
  .then(res => res.json())
  .then(data => {
    if (data.success) {
      console.log('✅ Real macOS notification triggered from HTML!');
    } else {
      console.warn('⚠️ Notification server error:', data.error);
    }
  })
  .catch(err => {
    console.warn('⚠️ Could not connect to Python notification server (http://localhost:5050/notify). Make sure `python3 server/bridge_server.py` is running!');
  });
};
