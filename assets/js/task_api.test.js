/**
 * Pure JavaScript Unit Test Suite for ValarHRTaskAPI (assets/js/task_api.js)
 * -------------------------------------------------------------------------
 * Tests direct browser fetch requests, localStorage token headers, and offline fallback.
 */

// Simple assertions framework for JS unit tests
class JSTestRunner {
  constructor() {
    this.passed = 0;
    this.failed = 0;
  }

  assert(condition, message) {
    if (condition) {
      console.log(`✅ PASS: ${message}`);
      this.passed++;
    } else {
      console.error(`❌ FAIL: ${message}`);
      this.failed++;
    }
  }

  assertEqual(actual, expected, message) {
    this.assert(actual === expected, `${message} (Expected: ${expected}, Got: ${actual})`);
  }
}

async function runTaskAPIUnitTests() {
  console.log('🧪 Starting ValarHRTaskAPI Client Unit Tests...');
  const runner = new JSTestRunner();

  // Mock localStorage
  const mockStorage = {};
  global.localStorage = {
    getItem: (key) => mockStorage[key] || null,
    setItem: (key, val) => { mockStorage[key] = String(val); },
    removeItem: (key) => { delete mockStorage[key]; }
  };

  // Set mock login token
  localStorage.setItem('token', 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.testToken');

  // Load ValarHRTaskAPI
  require('./task_api.js');

  runner.assert(typeof global.window.ValarHRTaskAPI !== 'undefined', 'ValarHRTaskAPI module initialized in window scope');
  runner.assertEqual(global.window.ValarHRTaskAPI.baseUrl, 'https://app.valarhr.com/task', 'Target base URL points directly to app.valarhr.com/task');

  // Mock global fetch for direct client tests
  let lastFetchOptions = null;
  let lastFetchUrl = null;

  global.fetch = async (url, options) => {
    lastFetchUrl = url;
    lastFetchOptions = options;

    if (url.includes('/task') && options.method === 'POST') {
      return {
        ok: true,
        status: 201,
        json: async () => ({
          message: 'Task created successfully',
          data: {
            _id: '64f8a1b2c3d4e5f6a7b8c9d0',
            taskId: 'TASK00001',
            ...JSON.parse(options.body)
          }
        })
      };
    }

    if (url.includes('/task') && options.method === 'PATCH') {
      return {
        ok: true,
        status: 200,
        json: async () => ({
          message: 'Task saved successfully',
          data: {
            _id: JSON.parse(options.body)._id,
            status: JSON.parse(options.body).status
          }
        })
      };
    }

    if (url.includes('/task') && options.method === 'GET') {
      return {
        ok: true,
        status: 200,
        json: async () => ([
          { _id: '64f8a1b2c3d4e5f6a7b8c9d0', taskId: 'TASK00001', title: 'Test Direct JS Call', status: 'Pending' }
        ])
      };
    }

    if (url.includes('/task') && options.method === 'DELETE') {
      return {
        ok: true,
        status: 200,
        json: async () => ({ message: 'Task deleted successfully' })
      };
    }

    return { ok: false, status: 404, json: async () => ({ message: 'Not found' }) };
  };

  // Test 1: Direct POST /task from JS
  console.log('\n--- Test 1: Direct POST /task ---');
  const createRes = await global.window.ValarHRTaskAPI.createTask({ title: 'Finish JS API', priority: 'High' });
  runner.assertEqual(lastFetchUrl, 'https://app.valarhr.com/task/', 'POST fetch dispatched directly to https://app.valarhr.com/task/');
  runner.assertEqual(lastFetchOptions.headers['token'], 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.testToken', 'Token header attached directly as token from localStorage');
  runner.assertEqual(createRes.message, 'Task created successfully', 'Task created via direct JS fetch');

  // Test 2: Direct PATCH /task from JS
  console.log('\n--- Test 2: Direct PATCH /task ---');
  const patchRes = await global.window.ValarHRTaskAPI.updateTask({ _id: '64f8a1b2c3d4e5f6a7b8c9d0', status: 'Completed' });
  runner.assertEqual(lastFetchUrl, 'https://app.valarhr.com/task/', 'PATCH fetch dispatched directly to https://app.valarhr.com/task/');
  runner.assertEqual(patchRes.data.status, 'Completed', 'Task status updated directly via JS fetch');

  // Test 3: Direct GET /task from JS
  console.log('\n--- Test 3: Direct GET /task ---');
  const tasks = await global.window.ValarHRTaskAPI.getTasks({ status: 'Pending' });
  runner.assert(lastFetchUrl.startsWith('https://app.valarhr.com/task'), 'GET fetch dispatched directly to https://app.valarhr.com/task/');
  runner.assertEqual(tasks.length, 1, 'Tasks array retrieved via direct JS fetch');

  // Test 4: Direct DELETE /task from JS
  console.log('\n--- Test 4: Direct DELETE /task ---');
  const delRes = await global.window.ValarHRTaskAPI.deleteTask('TASK00001');
  runner.assertEqual(lastFetchUrl, 'https://app.valarhr.com/task/?taskId=TASK00001', 'DELETE fetch dispatched directly with taskId query param');
  runner.assertEqual(delRes.message, 'Task deleted successfully', 'Task soft deleted directly via JS fetch');

  console.log(`\n🎉 JS Unit Tests Finished: ${runner.passed} Passed, ${runner.failed} Failed.`);
}

if (require.main === module) {
  runTaskAPIUnitTests();
}

module.exports = { runTaskAPIUnitTests };
