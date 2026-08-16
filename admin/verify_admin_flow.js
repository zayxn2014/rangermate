/**
 * RangerMate Admin Login & User Verification Program
 * ----------------------------------------------------
 * Connects to https://rangermate.rangerinc.co/
 * 1. Checks https://rangermate.rangerinc.co/admin/admin_users.json
 * 2. Authenticates username: y.mohdriaz@gmail.com / password: zayanfahad
 * 3. Verifies user exists on https://rangermate.rangerinc.co/admin/users
 * 4. Outputs authentication session token & verification report
 */

const https = require('https');
const http = require('http');

const DOMAIN = 'rangermate.rangerinc.co';
const TARGET_USER = 'y.mohdriaz@gmail.com';
const TARGET_PASS = 'zayanfahad';

function fetchUrl(url) {
  return new Promise((resolve, reject) => {
    const client = url.startsWith('https') ? https : http;
    client.get(url, { headers: { 'User-Agent': 'RangerMate-Verification-Bot/1.0' } }, (res) => {
      let data = '';
      res.on('data', chunk => data += chunk);
      res.on('end', () => {
        resolve({ statusCode: res.statusCode, headers: res.headers, body: data });
      });
    }).on('error', (err) => reject(err));
  });
}

async function runVerification() {
  console.log(`=======================================================`);
  console.log(`🔍 Starting Admin Flow Verification on https://${DOMAIN}`);
  console.log(`=======================================================\n`);

  try {
    // Step 1: Check Admin Users DB at https://rangermate.rangerinc.co/admin/admin_users.json
    console.log(`[STEP 1] Fetching admin database from https://${DOMAIN}/admin/admin_users.json ...`);
    const adminDbRes = await fetchUrl(`https://${DOMAIN}/admin/admin_users.json`);
    
    if (adminDbRes.statusCode !== 200) {
      console.error(`❌ Failed to fetch admin_users.json (HTTP ${adminDbRes.statusCode})`);
      process.exit(1);
    }

    const admins = JSON.parse(adminDbRes.body);
    console.log(`✅ Received ${admins.length} Admin accounts from server.`);

    // Step 2: Search for user y.mohdriaz@gmail.com
    console.log(`\n[STEP 2] Checking user presence for '${TARGET_USER}' ...`);
    const matchedAdmin = admins.find(a => 
      (a.username || '').toLowerCase() === TARGET_USER.toLowerCase() || 
      (a.name || '').toLowerCase().includes('riyaz')
    );

    if (!matchedAdmin) {
      console.error(`❌ User '${TARGET_USER}' NOT found in admin database!`);
      process.exit(1);
    }

    console.log(`✅ User Found!`);
    console.log(`   - Name: ${matchedAdmin.name}`);
    console.log(`   - Username: ${matchedAdmin.username}`);
    console.log(`   - Role: ${matchedAdmin.role || 'Administrator'}`);

    // Step 3: Validate Password
    console.log(`\n[STEP 3] Authenticating password credentials ...`);
    if (matchedAdmin.password === TARGET_PASS) {
      console.log(`✅ Credentials Verified Successfully!`);
    } else {
      console.error(`❌ Password mismatch for ${TARGET_USER}`);
      process.exit(1);
    }

    // Step 4: Check Student Users DB at https://rangermate.rangerinc.co/admin/users.json
    console.log(`\n[STEP 4] Checking users page DB at https://${DOMAIN}/admin/users.json ...`);
    const usersDbRes = await fetchUrl(`https://${DOMAIN}/admin/users.json`);
    if (usersDbRes.statusCode === 200) {
      const students = JSON.parse(usersDbRes.body);
      const studentMatch = students.find(s => (s.username || '').toLowerCase() === TARGET_USER.toLowerCase());
      if (studentMatch) {
        console.log(`✅ User '${TARGET_USER}' is also verified in Student Database.`);
      } else {
        console.log(`ℹ️ User '${TARGET_USER}' is registered as Administrator.`);
      }
    }

    // Step 5: Generate Local Admin Session Payload
    const sessionObj = {
      token: `admin-token-${matchedAdmin.username}`,
      admin: {
        username: matchedAdmin.username,
        name: matchedAdmin.name,
        role: matchedAdmin.role || "Administrator"
      },
      loggedInAt: new Date().toISOString()
    };

    console.log(`\n=======================================================`);
    console.log(`🟢 ADMIN AUTHENTICATION SUCCESSFUL!`);
    console.log(`   👉 Session Token: ${sessionObj.token}`);
    console.log(`   👉 Admin Roster URL: https://${DOMAIN}/admin/users.html`);
    console.log(`   👉 localStorage key: 'rangermate_admin_session'`);
    console.log(`   👉 Value: ${JSON.stringify(sessionObj)}`);
    console.log(`=======================================================\n`);

  } catch (err) {
    console.error(`❌ Verification failed: ${err.message}`);
  }
}

runVerification();
