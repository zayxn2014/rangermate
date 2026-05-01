const USERS = [
  { username: "admin", password: "1234" },
  { username: "zayan", password: "pass123" }
];

function login() {
  const username = document.getElementById("username").value;
  const password = document.getElementById("password").value;
  const msg = document.getElementById("msg");

  const user = USERS.find(
    u => u.username === username && u.password === password
  );

  if (user) {
    msg.style.color = "lightgreen";
    msg.innerText = "Login successful";

    setTimeout(() => {
      window.top.location.href = "dashboard.html";
    }, 500);

  } else {
    msg.style.color = "#f87171";
    msg.innerText = "Invalid credentials";
  }
}