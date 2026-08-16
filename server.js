#!/usr/bin/env node
/**
 * RangerMate Pure Node.js Backend Server
 * ---------------------------------------
 * Replaces Python servers and manages JSON databases:
 *   - Admin Accounts: admin/admin_users.json
 *   - Student Accounts: admin/users.json & login/users.json
 * 
 * Usage:
 *   node server.js
 */

const http = require('http');
const fs = require('fs');
const path = require('path');
const { exec, execSync } = require('child_process');

const PORT = 5060;
const PROJECT_ROOT = __dirname;
const ADMIN_DIR = path.join(PROJECT_ROOT, 'admin');
const LOGIN_DIR = path.join(PROJECT_ROOT, 'login');

const ADMIN_USERS_JSON_FILE = path.join(ADMIN_DIR, 'admin_users.json');
const STUDENT_USERS_JSON_FILE = path.join(ADMIN_DIR, 'users.json');
const LOGIN_USERS_JSON_FILE = path.join(LOGIN_DIR, 'users.json');

// --- MIME TYPES ---
const MIME_TYPES = {
  '.html': 'text/html; charset=UTF-8',
  '.css': 'text/css; charset=UTF-8',
  '.js': 'application/javascript; charset=UTF-8',
  '.json': 'application/json; charset=UTF-8',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.gif': 'image/gif',
  '.svg': 'image/svg+xml',
  '.ico': 'image/x-icon',
  '.mp3': 'audio/mpeg',
  '.woff': 'font/woff',
  '.woff2': 'font/woff2',
  '.ttf': 'font/ttf'
};

// --- DATABASE HELPERS ---
function loadJsonFile(filepath, fallbackData = []) {
  try {
    if (!fs.existsSync(filepath)) {
      saveJsonFile(filepath, fallbackData);
      return fallbackData;
    }
    const content = fs.readFileSync(filepath, 'utf8');
    return JSON.parse(content);
  } catch (err) {
    console.error(`[ERROR] Loading ${filepath}:`, err.message);
    return fallbackData;
  }
}

function saveJsonFile(filepath, data) {
  try {
    const dir = path.dirname(filepath);
    if (!fs.existsSync(dir)) {
      fs.mkdirSync(dir, { recursive: true });
    }
    fs.writeFileSync(filepath, JSON.stringify(data, null, 2), 'utf8');
    return true;
  } catch (err) {
    console.error(`[ERROR] Writing ${filepath}:`, err.message);
    return false;
  }
}

function loadAdminUsers() {
  const defaultAdmins = [
    {
      username: "zayan@admin.com",
      name: "Zayan Fahadudeen",
      password: "rangermate",
      role: "Administrator",
      createdAt: "2026-08-10T12:41:52.723471Z"
    },
    {
      username: "y.mohdriaz@gmail.com",
      name: "Riyaz Mohamed",
      password: "zayanfahad",
      role: "Administrator",
      createdAt: "2026-08-10T12:42:15.788464Z"
    }
  ];
  return loadJsonFile(ADMIN_USERS_JSON_FILE, defaultAdmins);
}

function saveAdminUsers(data, actionDesc = "Updated admin database") {
  const ok = saveJsonFile(ADMIN_USERS_JSON_FILE, data);
  if (ok) gitAutoSync(ADMIN_USERS_JSON_FILE, actionDesc);
  return ok;
}

function loadStudentUsers() {
  const defaultStudents = [
    {
      username: "zayan@admin.com",
      name: "Zayan Fahadudeen",
      password: "rangermate",
      role: "Student",
      createdAt: "2026-08-10T12:40:47.940091Z"
    },
    {
      username: "y.mohdriaz@gmail.com",
      name: "Riyaz Mohamed",
      password: "zayanfahad",
      role: "Student",
      createdAt: "2026-08-10T12:41:23.249850Z"
    }
  ];
  return loadJsonFile(STUDENT_USERS_JSON_FILE, defaultStudents);
}

function saveStudentUsers(data, actionDesc = "Updated student database") {
  const ok1 = saveJsonFile(STUDENT_USERS_JSON_FILE, data);
  const ok2 = saveJsonFile(LOGIN_USERS_JSON_FILE, data);
  try {
    const jsContent = `/**\n * RangerMate Student Users Code Database\n */\nwindow.RANGERMATE_USERS = ${JSON.stringify(data, null, 2)};\n`;
    fs.writeFileSync(path.join(LOGIN_DIR, 'users.js'), jsContent, 'utf8');
  } catch (e) {}
  if (ok1 || ok2) gitAutoSync(STUDENT_USERS_JSON_FILE, actionDesc);
  return ok1 && ok2;
}

function gitAutoSync(filePath, actionDesc = "Update user database") {
  try {
    const relFile = path.relative(PROJECT_ROOT, filePath);
    execSync(`git add "${relFile}"`, { cwd: PROJECT_ROOT, stdio: 'ignore' });
    execSync(`git commit -m "Auto-sync DB: ${actionDesc}"`, { cwd: PROJECT_ROOT, stdio: 'ignore' });
    const branch = execSync('git rev-parse --abbrev-ref HEAD', { cwd: PROJECT_ROOT, encoding: 'utf8' }).trim();
    execSync(`git push origin ${branch}`, { cwd: PROJECT_ROOT, stdio: 'ignore' });
    console.log(`[GIT AUTO-SYNC] Pushed ${relFile} (${actionDesc}) to origin/${branch}`);
  } catch (err) {
    console.log(`[GIT AUTO-SYNC NOTE] Local save completed. Git sync note: ${err.message}`);
  }
}

function mergeToMaster() {
  try {
    execSync('git add admin/users.json admin/admin_users.json login/users.json', { cwd: PROJECT_ROOT, stdio: 'ignore' });
    const statusOut = execSync('git status --porcelain', { cwd: PROJECT_ROOT, encoding: 'utf8' }).trim();
    if (statusOut) {
      execSync('git commit -m "Admin Portal: Save changes & merge to main/master"', { cwd: PROJECT_ROOT, stdio: 'ignore' });
    }
    execSync('git fetch origin', { cwd: PROJECT_ROOT, stdio: 'ignore' });
    execSync('git merge origin/main -m "Merge remote main into local branch"', { cwd: PROJECT_ROOT, stdio: 'ignore' });

    const branch = execSync('git rev-parse --abbrev-ref HEAD', { cwd: PROJECT_ROOT, encoding: 'utf8' }).trim();
    let pushed = false;
    try { execSync(`git push origin ${branch}:main`, { cwd: PROJECT_ROOT, stdio: 'ignore' }); pushed = true; } catch (e) {}
    try { execSync(`git push origin ${branch}:master`, { cwd: PROJECT_ROOT, stdio: 'ignore' }); pushed = true; } catch (e) {}
    try { execSync(`git push origin ${branch}`, { cwd: PROJECT_ROOT, stdio: 'ignore' }); pushed = true; } catch (e) {}

    if (pushed) {
      console.log("[GIT MERGE MASTER] Successfully merged database code to production master/main branch!");
      return { success: true, message: "Successfully merged user database code to production master/main code!" };
    } else {
      return { success: false, message: "Git push failed." };
    }
  } catch (err) {
    console.error("[GIT MERGE MASTER ERROR]", err.message);
    return { success: false, message: err.message };
  }
}

function triggerMacOsNotification(title, message, sound = 'Glass', subtitle = '') {
  if (process.platform !== 'darwin') {
    return { success: false, message: "Desktop notifications via osascript only supported on macOS." };
  }
  const safeTitle = (title || 'RangerMate').replace(/"/g, '\\"');
  const safeMsg = (message || '').replace(/"/g, '\\"');
  const safeSound = (sound || 'Glass').replace(/"/g, '\\"');
  const safeSub = (subtitle || '').replace(/"/g, '\\"');

  let script = `display notification "${safeMsg}" with title "${safeTitle}"`;
  if (safeSub) script += ` subtitle "${safeSub}"`;
  if (safeSound) script += ` sound name "${safeSound}"`;

  try {
    execSync(`osascript -e '${script}'`);
    return { success: true, message: "Notification sent successfully!" };
  } catch (err) {
    return { success: false, message: err.message };
  }
}

// --- JSON FILE DATABASE & AUTO-DEPLOY MANAGER ---
function getSafeJsonPath(relPath) {
  if (!relPath) return null;
  const normalized = path.normalize(relPath).replace(/\\/g, '/').replace(/^\/+/, '');
  if (normalized.includes('..') || !normalized.endsWith('.json')) {
    return null;
  }
  const fullPath = path.join(PROJECT_ROOT, normalized);
  if (!fullPath.startsWith(PROJECT_ROOT)) {
    return null;
  }
  return { relPath: normalized, fullPath };
}

function listManagedJsonFiles() {
  return [
    { name: "Admin Accounts DB", path: "database/admin_users.json", description: "Admin user credentials & permissions" },
    { name: "Student Accounts DB", path: "database/users.json", description: "Student accounts primary database" },
    { name: "Tasks & To-Do DB", path: "database/tasks.json", description: "Tasks, priorities & to-do items database" },
    { name: "Notes & Notebooks DB", path: "database/notes.json", description: "Study notes, notebooks & tags database" },
    { name: "Flashcards DB", path: "database/flashcards.json", description: "Decks & flashcards revision database" },
    { name: "Quizzes DB", path: "database/quizzes.json", description: "Quizzes, questions & user score history" },
    { name: "Lessons & Courses DB", path: "database/lessons.json", description: "Courses, modules & study topics database" },
    { name: "Study Planner DB", path: "database/study_planner.json", description: "Study schedules, goals & calendar events" },
    { name: "Pomodoro Sessions DB", path: "database/pomodoro.json", description: "Focus timer logs & productivity sessions" },
    { name: "Progress Analytics DB", path: "database/progress.json", description: "Student progress, hours & streak analytics" },
    { name: "System Settings DB", path: "database/settings.json", description: "Application configuration & preferences" },
    { name: "Legacy Admin Users", path: "admin/admin_users.json", description: "Legacy path copy of admin_users.json" },
    { name: "Legacy Student Users", path: "admin/users.json", description: "Legacy path copy of users.json" },
    { name: "Login Sync Mirror", path: "login/users.json", description: "Login authentication user database copy" }
  ];
}

function readManagedJson(relPath) {
  const safe = getSafeJsonPath(relPath);
  if (!safe || !fs.existsSync(safe.fullPath)) {
    return { success: false, message: `File '${relPath}' not found or invalid.` };
  }
  try {
    const content = fs.readFileSync(safe.fullPath, 'utf8');
    return { success: true, file: safe.relPath, content };
  } catch (err) {
    return { success: false, message: `Error reading file: ${err.message}` };
  }
}

function saveAndAutoDeployJson(relPath, contentData, actionDesc = "Saved JSON from Admin Portal") {
  const safe = getSafeJsonPath(relPath);
  if (!safe) {
    return { success: false, message: `Invalid or unauthorized JSON file path: ${relPath}` };
  }

  let parsed;
  try {
    parsed = typeof contentData === 'object' ? contentData : JSON.parse(contentData);
  } catch (err) {
    return { success: false, message: `JSON Syntax Error: ${err.message}` };
  }

  const formatted = JSON.stringify(parsed, null, 2);
  const ok = saveJsonFile(safe.fullPath, parsed);
  if (!ok) {
    return { success: false, message: `Failed to write JSON file to ${safe.relPath}` };
  }

  // If student users database was edited, synchronize all copies
  if (safe.relPath === 'admin/users.json' || safe.relPath === 'login/users.json') {
    saveJsonFile(STUDENT_USERS_JSON_FILE, parsed);
    saveJsonFile(LOGIN_USERS_JSON_FILE, parsed);
    try {
      const jsContent = `/**\n * RangerMate Student Users Code Database\n */\nwindow.RANGERMATE_USERS = ${formatted};\n`;
      fs.writeFileSync(path.join(LOGIN_DIR, 'users.js'), jsContent, 'utf8');
    } catch (e) {}
  }

  // Execute Git Auto-Sync & Push Auto-Deploy
  let deployResult = { deployed: false, gitMessage: "" };
  try {
    gitAutoSync(safe.fullPath, `${actionDesc} (${safe.relPath})`);
    const mergeRes = mergeToMaster();
    deployResult.deployed = mergeRes.success;
    deployResult.gitMessage = mergeRes.message;
  } catch (gitErr) {
    deployResult.gitMessage = gitErr.message;
  }

  return {
    success: true,
    message: `JSON saved successfully to '${safe.relPath}'! ${deployResult.deployed ? 'Auto-deployed to production main/master branch.' : 'Local save complete (git status: ' + deployResult.gitMessage + ').'}`,
    file: safe.relPath,
    deployed: deployResult.deployed,
    timestamp: new Date().toISOString()
  };
}

// --- HTTP SERVER ---
function sendJson(res, statusCode, data) {
  res.writeHead(statusCode, {
    'Content-Type': 'application/json',
    'Access-Control-Allow-Origin': '*',
    'Access-Control-Allow-Methods': 'GET, POST, DELETE, OPTIONS',
    'Access-Control-Allow-Headers': 'Content-Type, Authorization'
  });
  res.end(JSON.stringify(data));
}

function readBodyJson(req) {
  return new Promise((resolve) => {
    let body = '';
    req.on('data', chunk => { body += chunk.toString(); });
    req.on('end', () => {
      try {
        resolve(body ? JSON.parse(body) : {});
      } catch (e) {
        resolve({});
      }
    });
  });
}

function serveStaticFile(res, reqPath) {
  let cleanPath = decodeURIComponent(reqPath.split('?')[0]).replace(/\/+$/, '');

  if (cleanPath === '' || cleanPath === '/admin' || cleanPath === '/admin/index.html') {
    cleanPath = '/admin/admin_users.html';
  } else if (cleanPath === '/login') {
    cleanPath = '/login/index.html';
  }

  let filePath = path.join(PROJECT_ROOT, cleanPath);
  if (fs.existsSync(filePath) && fs.statSync(filePath).isDirectory()) {
    filePath = path.join(filePath, 'index.html');
  }

  if (!fs.existsSync(filePath) || !fs.statSync(filePath).isFile()) {
    res.writeHead(404, { 'Content-Type': 'text/plain', 'Access-Control-Allow-Origin': '*' });
    res.end('404 Not Found');
    return;
  }

  const ext = path.extname(filePath).toLowerCase();
  const contentType = MIME_TYPES[ext] || 'application/octet-stream';

  fs.readFile(filePath, (err, content) => {
    if (err) {
      res.writeHead(500, { 'Content-Type': 'text/plain' });
      res.end('500 Internal Server Error');
    } else {
      res.writeHead(200, {
        'Content-Type': contentType,
        'Access-Control-Allow-Origin': '*'
      });
      res.end(content);
    }
  });
}

const server = http.createServer(async (req, res) => {
  if (req.method === 'OPTIONS') {
    res.writeHead(200, {
      'Access-Control-Allow-Origin': '*',
      'Access-Control-Allow-Methods': 'GET, POST, DELETE, OPTIONS',
      'Access-Control-Allow-Headers': 'Content-Type, Authorization'
    });
    res.end();
    return;
  }

  const reqUrl = req.url.split('?')[0].replace(/\/+$/, '');

  // --- API GET ROUTES ---
  if (req.method === 'GET') {
    if (reqUrl === '/api/admin/json/list' || reqUrl === '/api/admin/json/files') {
      return sendJson(res, 200, { success: true, files: listManagedJsonFiles() });
    }
    if (reqUrl === '/api/admin/json/read') {
      const urlObj = new URL(req.url, `http://${req.headers.host || 'localhost'}`);
      const file = urlObj.searchParams.get('file') || 'admin/admin_users.json';
      const result = readManagedJson(file);
      return sendJson(res, result.success ? 200 : 404, result);
    }
    if (reqUrl === '/api/tasks') {
      return sendJson(res, 200, { success: true, data: loadJsonFile(path.join(PROJECT_ROOT, 'database/tasks.json')) });
    }
    if (reqUrl === '/api/notes') {
      return sendJson(res, 200, { success: true, data: loadJsonFile(path.join(PROJECT_ROOT, 'database/notes.json')) });
    }
    if (reqUrl === '/api/flashcards') {
      return sendJson(res, 200, { success: true, data: loadJsonFile(path.join(PROJECT_ROOT, 'database/flashcards.json')) });
    }
    if (reqUrl === '/api/quizzes') {
      return sendJson(res, 200, { success: true, data: loadJsonFile(path.join(PROJECT_ROOT, 'database/quizzes.json')) });
    }
    if (reqUrl === '/api/lessons') {
      return sendJson(res, 200, { success: true, data: loadJsonFile(path.join(PROJECT_ROOT, 'database/lessons.json')) });
    }
    if (reqUrl === '/api/study-planner') {
      return sendJson(res, 200, { success: true, data: loadJsonFile(path.join(PROJECT_ROOT, 'database/study_planner.json')) });
    }
    if (reqUrl === '/api/pomodoro') {
      return sendJson(res, 200, { success: true, data: loadJsonFile(path.join(PROJECT_ROOT, 'database/pomodoro.json')) });
    }
    if (reqUrl === '/api/progress') {
      return sendJson(res, 200, { success: true, data: loadJsonFile(path.join(PROJECT_ROOT, 'database/progress.json')) });
    }
    if (reqUrl === '/api/database/export') {
      return sendJson(res, 200, {
        success: true,
        exportedAt: new Date().toISOString(),
        databases: {
          adminUsers: loadJsonFile(path.join(PROJECT_ROOT, 'database/admin_users.json')),
          users: loadJsonFile(path.join(PROJECT_ROOT, 'database/users.json')),
          tasks: loadJsonFile(path.join(PROJECT_ROOT, 'database/tasks.json')),
          notes: loadJsonFile(path.join(PROJECT_ROOT, 'database/notes.json')),
          flashcards: loadJsonFile(path.join(PROJECT_ROOT, 'database/flashcards.json')),
          quizzes: loadJsonFile(path.join(PROJECT_ROOT, 'database/quizzes.json')),
          lessons: loadJsonFile(path.join(PROJECT_ROOT, 'database/lessons.json')),
          studyPlanner: loadJsonFile(path.join(PROJECT_ROOT, 'database/study_planner.json')),
          pomodoro: loadJsonFile(path.join(PROJECT_ROOT, 'database/pomodoro.json')),
          progress: loadJsonFile(path.join(PROJECT_ROOT, 'database/progress.json')),
          settings: loadJsonFile(path.join(PROJECT_ROOT, 'database/settings.json'))
        }
      });
    }

    if (reqUrl === '/api/admin/users') {
      const users = loadAdminUsers();
      return sendJson(res, 200, { success: true, users });
    }
    if (reqUrl === '/api/users' || reqUrl === '/api/student/users') {
      const users = loadStudentUsers();
      return sendJson(res, 200, { success: true, users });
    }
    if (reqUrl === '/api/settings' || reqUrl === '/api/user/profile') {
      const settings = loadJsonFile(path.join(PROJECT_ROOT, 'database/settings.json'));
      const students = loadStudentUsers();
      return sendJson(res, 200, {
        success: true,
        nodeVersion: process.version,
        platform: process.platform,
        uptime: process.uptime(),
        profile: students[0] || {},
        settings
      });
    }
    return serveStaticFile(res, req.url);
  }

  // --- API POST ROUTES ---
  if (req.method === 'POST') {
    const data = await readBodyJson(req);

    if (reqUrl === '/notify') {
      const result = triggerMacOsNotification(data.title, data.message, data.sound, data.subtitle);
      return sendJson(res, result.success ? 200 : 500, result);
    }

    if (reqUrl === '/api/tasks') {
      const result = saveAndAutoDeployJson('database/tasks.json', data.tasks || data, "Updated tasks database");
      return sendJson(res, result.success ? 200 : 400, result);
    }
    if (reqUrl === '/api/notes') {
      const result = saveAndAutoDeployJson('database/notes.json', data.notes || data, "Updated notes database");
      return sendJson(res, result.success ? 200 : 400, result);
    }
    if (reqUrl === '/api/flashcards') {
      const result = saveAndAutoDeployJson('database/flashcards.json', data.decks || data, "Updated flashcards database");
      return sendJson(res, result.success ? 200 : 400, result);
    }
    if (reqUrl === '/api/quizzes') {
      const result = saveAndAutoDeployJson('database/quizzes.json', data.quizzes || data, "Updated quizzes database");
      return sendJson(res, result.success ? 200 : 400, result);
    }
    if (reqUrl === '/api/lessons') {
      const result = saveAndAutoDeployJson('database/lessons.json', data.lessons || data, "Updated lessons database");
      return sendJson(res, result.success ? 200 : 400, result);
    }
    if (reqUrl === '/api/study-planner') {
      const result = saveAndAutoDeployJson('database/study_planner.json', data.events || data, "Updated study planner database");
      return sendJson(res, result.success ? 200 : 400, result);
    }
    if (reqUrl === '/api/pomodoro') {
      const current = loadJsonFile(path.join(PROJECT_ROOT, 'database/pomodoro.json'), []);
      if (Array.isArray(current)) current.push(data);
      const result = saveAndAutoDeployJson('database/pomodoro.json', current, "Logged pomodoro session");
      return sendJson(res, result.success ? 200 : 400, result);
    }
    if (reqUrl === '/api/progress') {
      const result = saveAndAutoDeployJson('database/progress.json', data, "Updated progress database");
      return sendJson(res, result.success ? 200 : 400, result);
    }
    if (reqUrl === '/api/settings') {
      const result = saveAndAutoDeployJson('database/settings.json', data, "Updated system settings");
      return sendJson(res, result.success ? 200 : 400, result);
    }
    if (reqUrl === '/api/database/import') {
      const dbs = data.databases || data;
      if (dbs.adminUsers) saveAndAutoDeployJson('database/admin_users.json', dbs.adminUsers, "Imported adminUsers");
      if (dbs.users) saveAndAutoDeployJson('database/users.json', dbs.users, "Imported users");
      if (dbs.tasks) saveAndAutoDeployJson('database/tasks.json', dbs.tasks, "Imported tasks");
      if (dbs.notes) saveAndAutoDeployJson('database/notes.json', dbs.notes, "Imported notes");
      if (dbs.flashcards) saveAndAutoDeployJson('database/flashcards.json', dbs.flashcards, "Imported flashcards");
      if (dbs.quizzes) saveAndAutoDeployJson('database/quizzes.json', dbs.quizzes, "Imported quizzes");
      if (dbs.lessons) saveAndAutoDeployJson('database/lessons.json', dbs.lessons, "Imported lessons");
      if (dbs.studyPlanner) saveAndAutoDeployJson('database/study_planner.json', dbs.studyPlanner, "Imported studyPlanner");
      if (dbs.pomodoro) saveAndAutoDeployJson('database/pomodoro.json', dbs.pomodoro, "Imported pomodoro");
      if (dbs.progress) saveAndAutoDeployJson('database/progress.json', dbs.progress, "Imported progress");
      if (dbs.settings) saveAndAutoDeployJson('database/settings.json', dbs.settings, "Imported settings");
      return sendJson(res, 200, { success: true, message: "Full database package imported & deployed successfully!" });
    }

    if (reqUrl === '/api/admin/json/read') {
      const file = data.file || 'admin/admin_users.json';
      const result = readManagedJson(file);
      return sendJson(res, result.success ? 200 : 404, result);
    }

    if (reqUrl === '/api/admin/json/save') {
      const file = data.file || data.path;
      const content = data.content !== undefined ? data.content : data.json;
      const action = data.action || data.description || "Saved JSON from Admin Portal";
      if (!file || content === undefined) {
        return sendJson(res, 400, { success: false, message: "File path and JSON content are required." });
      }
      const result = saveAndAutoDeployJson(file, content, action);
      return sendJson(res, result.success ? 200 : 400, result);
    }

    if (reqUrl === '/api/admin/json/deploy' || reqUrl === '/api/admin/deploy') {
      const result = mergeToMaster();
      return sendJson(res, result.success ? 200 : 500, result);
    }

    if (reqUrl === '/api/admin/merge-master' || reqUrl === '/api/admin/merge') {
      const result = mergeToMaster();
      return sendJson(res, result.success ? 200 : 500, result);
    }

    if (reqUrl === '/api/user/profile/update' || reqUrl === '/api/settings/profile/update') {
      const name = String(data.name || '').trim();
      const email = String(data.email || '').trim();
      const oldName = String(data.oldName || '').trim();

      if (!name) {
        return sendJson(res, 400, { success: false, message: "Full Name is required." });
      }

      const students = loadStudentUsers();
      let updated = false;
      for (const s of students) {
        if ((email && (s.username || '').toLowerCase() === email.toLowerCase()) ||
            (name && (s.name || '').toLowerCase() === name.toLowerCase()) ||
            (oldName && (s.name || '').toLowerCase() === oldName.toLowerCase())) {
          s.name = name;
          if (email) s.username = email;
          updated = true;
          break;
        }
      }

      if (!updated && students.length > 0) {
        students[0].name = name;
        if (email) students[0].username = email;
        updated = true;
      }

      if (updated) {
        saveStudentUsers(students, `Update profile for ${name}`);
        return sendJson(res, 200, { success: true, message: "Profile saved successfully!" });
      } else {
        return sendJson(res, 404, { success: false, message: "User profile not found." });
      }
    }

    // --- ADMIN USER MANAGEMENT ---
    if (reqUrl === '/api/admin/login') {
      const loginId = String(data.username || data.email || '').trim().toLowerCase();
      const password = String(data.password || '');

      if (!loginId || !password) {
        return sendJson(res, 400, { success: false, message: "Username and password required." });
      }

      const admins = loadAdminUsers();
      const matched = admins.find(a => {
        const uUser = String(a.username || '').toLowerCase();
        const uName = String(a.name || '').toLowerCase();
        return (loginId === uUser || loginId === uName) && String(a.password || '') === password;
      });

      if (matched) {
        return sendJson(res, 200, {
          success: true,
          token: `admin-token-${matched.username}`,
          user: { username: matched.username, name: matched.name, role: matched.role || "Administrator" }
        });
      } else {
        return sendJson(res, 401, { success: false, message: "Invalid Admin username or password." });
      }
    }

    if (reqUrl === '/api/admin/users') {
      const username = String(data.username || '').trim();
      const name = String(data.name || '').trim();
      const password = String(data.password || '').trim();

      if (!username || !name || !password) {
        return sendJson(res, 400, { success: false, message: "Username, name, and password required." });
      }

      const admins = loadAdminUsers();
      if (admins.some(a => (a.username || '').toLowerCase() === username.toLowerCase())) {
        return sendJson(res, 400, { success: false, message: `Admin user '${username}' already exists.` });
      }

      const newAdmin = {
        username,
        name,
        password,
        role: "Administrator",
        createdAt: new Date().toISOString()
      };
      admins.push(newAdmin);
      if (saveAdminUsers(admins, `Added admin user '${username}'`)) {
        return sendJson(res, 201, { success: true, message: "Admin user added successfully to admin/admin_users.json!", user: newAdmin, users: admins });
      } else {
        return sendJson(res, 500, { success: false, message: "Failed to save admin user." });
      }
    }

    if (reqUrl === '/api/admin/users/edit' || reqUrl === '/api/admin/users/update') {
      const oldUsername = String(data.oldUsername || data.username || '').trim();
      const newUsername = String(data.newUsername || data.username || '').trim();
      const name = String(data.name || '').trim();
      const password = String(data.password || '').trim();

      const admins = loadAdminUsers();
      const target = admins.find(a => (a.username || '').toLowerCase() === oldUsername.toLowerCase());
      if (target) {
        target.name = name;
        if (newUsername) target.username = newUsername;
        if (password) target.password = password;
        saveAdminUsers(admins, `Updated admin user '${newUsername || oldUsername}'`);
        return sendJson(res, 200, { success: true, message: `Admin user updated successfully!`, users: admins });
      } else {
        return sendJson(res, 404, { success: false, message: `Admin user '${oldUsername}' not found.` });
      }
    }

    if (reqUrl === '/api/admin/users/delete') {
      const username = String(data.username || '').trim();
      const admins = loadAdminUsers();
      const filtered = admins.filter(a => (a.username || '').toLowerCase() !== username.toLowerCase());
      if (filtered.length === admins.length) {
        return sendJson(res, 404, { success: false, message: `Admin user '${username}' not found.` });
      }
      saveAdminUsers(filtered, `Deleted admin user '${username}'`);
      return sendJson(res, 200, { success: true, message: `Admin user '${username}' deleted.`, users: filtered });
    }

    // --- STUDENT USER MANAGEMENT ---
    if (reqUrl === '/api/users/edit' || reqUrl === '/api/users/update' || reqUrl === '/api/student/users/edit') {
      const oldUsername = String(data.oldUsername || data.username || '').trim();
      const newUsername = String(data.newUsername || data.username || '').trim();
      const name = String(data.name || '').trim();
      const password = String(data.password || '').trim();

      const students = loadStudentUsers();
      const target = students.find(s => (s.username || '').toLowerCase() === oldUsername.toLowerCase());
      if (target) {
        target.name = name;
        if (newUsername) target.username = newUsername;
        if (password) target.password = password;
        saveStudentUsers(students, `Updated student user '${newUsername || oldUsername}'`);
        return sendJson(res, 200, { success: true, message: "Student user updated successfully!", users: students });
      } else {
        return sendJson(res, 404, { success: false, message: `Student user '${oldUsername}' not found.` });
      }
    }

    if (reqUrl === '/api/users' || reqUrl === '/api/student/users') {
      const username = String(data.username || '').trim();
      const name = String(data.name || '').trim();
      const password = String(data.password || '').trim();

      if (!username || !name || !password) {
        return sendJson(res, 400, { success: false, message: "Username, name, and password required." });
      }

      const students = loadStudentUsers();
      if (students.some(s => (s.username || '').toLowerCase() === username.toLowerCase())) {
        return sendJson(res, 400, { success: false, message: `Student user '${username}' already exists.` });
      }

      const newStudent = {
        username,
        name,
        password,
        role: "Student",
        createdAt: new Date().toISOString()
      };
      students.push(newStudent);
      if (saveStudentUsers(students, `Added student user '${username}'`)) {
        return sendJson(res, 201, { success: true, message: "Student user added successfully to admin/users.json!", user: newStudent, users: students });
      } else {
        return sendJson(res, 500, { success: false, message: "Failed to save student user." });
      }
    }

    if (reqUrl === '/api/users/delete') {
      const username = String(data.username || '').trim();
      const students = loadStudentUsers();
      const filtered = students.filter(s => (s.username || '').toLowerCase() !== username.toLowerCase());
      if (filtered.length === students.length) {
        return sendJson(res, 404, { success: false, message: `Student user '${username}' not found.` });
      }
      saveStudentUsers(filtered, `Deleted student user '${username}'`);
      return sendJson(res, 200, { success: true, message: `Student user '${username}' deleted.`, users: filtered });
    }

    if (reqUrl === '/api/login') {
      const loginId = String(data.email || data.username || '').trim().toLowerCase();
      const password = String(data.password || '');

      if (!loginId || !password) {
        return sendJson(res, 400, { success: false, message: "Please fill in all fields." });
      }

      const students = loadStudentUsers();
      const matched = students.find(s => {
        const uUser = String(s.username || '').toLowerCase();
        const uName = String(s.name || '').toLowerCase();
        return (loginId === uUser || loginId === uName || loginId.split('@')[0] === uUser) && String(s.password || '') === password;
      });

      if (matched) {
        return sendJson(res, 200, {
          success: true,
          token: `student-token-${matched.username}`,
          user: {
            username: matched.username,
            name: matched.name,
            role: matched.role || "Student Member",
            email: `${matched.username}@student.rangermate.edu`
          }
        });
      } else {
        return sendJson(res, 401, { success: false, message: "Invalid username or password." });
      }
    }

    return sendJson(res, 404, { success: false, message: "Endpoint not found." });
  }
});

function startServer(preferredPort = PORT) {
  const candidatePorts = [preferredPort, 5060, 5061, 5062, 5063, 5050, 3000, 8080];
  let portIndex = 0;

  function tryBind() {
    if (portIndex >= candidatePorts.length) {
      console.error("[ERROR] Could not bind server to any candidate port.");
      process.exit(1);
    }
    const currentPort = candidatePorts[portIndex];
    server.listen(currentPort, () => {
      console.log(`\n=======================================================`);
      console.log(`🟢 RangerMate Node.js Server ACTIVE on http://127.0.0.1:${currentPort}`);
      console.log(`   👉 Admin Login:  http://127.0.0.1:${currentPort}/admin/login.html`);
      console.log(`   👉 Admin Portal: http://127.0.0.1:${currentPort}/admin/`);
      console.log(`   👉 Student Login:http://127.0.0.1:${currentPort}/login/`);
      console.log(`   📁 Admin DB:    ${ADMIN_USERS_JSON_FILE}`);
      console.log(`   📁 Student DB:  ${STUDENT_USERS_JSON_FILE}`);
      console.log(`=======================================================\n`);
    }).on('error', (err) => {
      if (err.code === 'EADDRINUSE') {
        portIndex++;
        tryBind();
      } else {
        console.error("[SERVER ERROR]", err);
      }
    });
  }

  tryBind();
}

startServer();
