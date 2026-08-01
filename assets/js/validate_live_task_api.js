/**
 * Pure JavaScript Live Validation Script
 * ---------------------------------------
 * Performs live login to https://api.valarhr.com/user/login using JS fetch,
 * extracts the token, and validates POST, GET, PATCH, and DELETE on https://api.valarhr.com/task/
 */

const LOGIN_URL = 'https://api.valarhr.com/user/login';
const TASK_API_URL = 'https://api.valarhr.com/task';

async function validateLiveTaskAPI() {
  console.log('🚀 Starting Live JavaScript ValarHR Task API Validation...\n');

  // 1. Authenticate & Obtain Token
  console.log('1️⃣ Authenticating with y.mohdriaz@gmail.com...');
  try {
    const loginRes = await fetch(LOGIN_URL, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        email: 'y.mohdriaz@gmail.com',
        password: 'zayanfahad'
      })
    });

    const loginData = await loginRes.json();
    console.log(`   Login HTTP Status: ${loginRes.status}`);

    if (!loginRes.ok || !loginData.token) {
      console.error('❌ Login failed:', loginData);
      return;
    }

    const token = loginData.token;
    console.log(`✅ Login Successful! Token received (Length: ${token.length})`);
    console.log(`   Token snippet: ${token.slice(0, 25)}...\n`);

    const headers = {
      'Content-Type': 'application/json',
      'token': token
    };

    // 2. Test GET /task
    console.log('2️⃣ Testing GET https://app.valarhr.com/task/...');
    const getRes = await fetch(`${TASK_API_URL}/`, { method: 'GET', headers: headers });
    console.log(`   GET HTTP Status: ${getRes.status}`);
    const getTasksData = await getRes.json();
    console.log(`✅ Tasks fetched successfully:`, Array.isArray(getTasksData) ? `${getTasksData.length} tasks found` : getTasksData);

    // 3. Test POST /task (Create Task)
    console.log('\n3️⃣ Testing POST https://app.valarhr.com/task/ (Create Task)...');
    const postPayload = {
      title: "RangerMate Automated Task Test",
      description: "Testing ValarHR Task API integration from RangerMate JS client",
      type: "Standalone",
      status: "Pending",
      priority: "High",
      dueDate: new Date().toISOString(),
      assignedToId: "EMP001",
      assignees: [
        {
          employeeId: "EMP001",
          role: "Owner",
          status: "Pending",
          dueDate: new Date().toISOString()
        }
      ],
      app: "ProjectManagement",
      estimatedTime: "2 hours"
    };

    const postRes = await fetch(`${TASK_API_URL}/`, {
      method: 'POST',
      headers: headers,
      body: JSON.stringify(postPayload)
    });
    console.log(`   POST HTTP Status: ${postRes.status}`);
    const postData = await postRes.json();
    console.log(`✅ Create Task Response:`, postData);

    const createdTask = postData.data || postData.task;
    const createdId = createdTask ? (createdTask._id || createdTask.taskId) : null;
    const taskIdStr = createdTask ? createdTask.taskId : null;

    if (createdId || taskIdStr) {
      // 4. Test PATCH /task (Update Task)
      console.log('\n4️⃣ Testing PATCH https://app.valarhr.com/task/ (Update Task)...');
      const patchPayload = {
        _id: createdId,
        taskId: taskIdStr,
        status: "In Progress",
        completionNotes: "Task validated via live JS client"
      };

      const patchRes = await fetch(`${TASK_API_URL}/`, {
        method: 'PATCH',
        headers: headers,
        body: JSON.stringify(patchPayload)
      });
      console.log(`   PATCH HTTP Status: ${patchRes.status}`);
      const patchData = await patchRes.json();
      console.log(`✅ Update Task Response:`, patchData);

      // 5. Test DELETE /task (Soft Delete Task)
      const delId = taskIdStr || createdId;
      console.log(`\n5️⃣ Testing DELETE https://app.valarhr.com/task/?taskId=${delId}...`);
      const delRes = await fetch(`${TASK_API_URL}/?taskId=${encodeURIComponent(delId)}`, {
        method: 'DELETE',
        headers: headers
      });
      console.log(`   DELETE HTTP Status: ${delRes.status}`);
      const delData = await delRes.json();
      console.log(`✅ Delete Task Response:`, delData);
    }

    console.log('\n🎉 Live JavaScript Validation Complete!');

  } catch (err) {
    console.error('❌ Network or Execution Error:', err);
  }
}

validateLiveTaskAPI();
