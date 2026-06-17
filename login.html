<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>RangerMate Login</title>

<style>
*{
    margin:0;
    padding:0;
    box-sizing:border-box;
    font-family:'Segoe UI',sans-serif;
}

body{
    min-height:100vh;
    background:linear-gradient(135deg,#4f46e5,#7c3aed,#2563eb);
    display:flex;
    overflow:hidden;
}

.left-panel{
    flex:1;
    color:white;
    display:flex;
    flex-direction:column;
    justify-content:center;
    padding:100px;
}

.left-panel h1{
    font-size:80px;
    font-weight:800;
    margin-bottom:20px;
}

.left-panel p{
    font-size:22px;
    line-height:1.8;
    max-width:600px;
    opacity:0.95;
}

.login-container{
    width:650px;
    background:rgba(255,255,255,0.12);
    backdrop-filter:blur(20px);
    border-left:1px solid rgba(255,255,255,0.15);
    display:flex;
    flex-direction:column;
    justify-content:center;
    padding:70px;
}

.login-container h2{
    color:white;
    font-size:36px;
    margin-bottom:10px;
}

.subtitle{
    color:rgba(255,255,255,0.8);
    margin-bottom:35px;
}

.input-group{
    margin-bottom:20px;
}

.input-group input{
    width:100%;
    padding:16px;
    border:none;
    border-radius:12px;
    font-size:16px;
    outline:none;
}

.password-box{
    position:relative;
}

.password-box input{
    padding-right:95px;
}

.toggle-btn{
    position:absolute;
    right:8px;
    top:50%;
    transform:translateY(-50%);
    background:#4f46e5;
    color:white;
    border:none;
    border-radius:8px;
    padding:8px 14px;
    font-size:13px;
    font-weight:600;
    cursor:pointer;
    transition:0.3s;
}

.toggle-btn:hover{
    background:#4338ca;
}

.login-btn{
    width:100%;
    padding:16px;
    border:none;
    border-radius:12px;
    background:white;
    color:#4f46e5;
    font-weight:700;
    font-size:17px;
    cursor:pointer;
    transition:0.3s;
}

.login-btn:hover{
    transform:translateY(-2px);
}

.login-btn:disabled{
    opacity:0.7;
    cursor:not-allowed;
}

#loading{
    color:white;
    text-align:center;
    margin-top:15px;
}

#error{
    color:#ffd0d0;
    text-align:center;
    margin-top:15px;
}

@media(max-width:1000px){

    body{
        flex-direction:column;
    }

    .left-panel{
        text-align:center;
        padding:50px 30px;
    }

    .left-panel h1{
        font-size:55px;
    }

    .left-panel p{
        max-width:100%;
    }

    .login-container{
        width:100%;
        border-left:none;
        border-top:1px solid rgba(255,255,255,0.15);
        padding:40px;
    }
}
</style>
</head>
<body>

<div class="left-panel">
    <h1>RangerMate</h1>
    <p>
        Welcome back to RangerMate. 
    </p>
</div>

<div class="login-container">

    <h2>Welcome Back</h2>
    <p class="subtitle">Sign in to your account</p>

    <div class="input-group">
        <input
            type="email"
            id="email"
            placeholder="Email Address"
            autocomplete="email">
    </div>

    <div class="input-group">
        <div class="password-box">

            <input
                type="password"
                id="password"
                placeholder="Password"
                autocomplete="current-password">

            <button
                type="button"
                id="toggleBtn"
                class="toggle-btn"
                onclick="togglePassword()">
                Show
            </button>

        </div>
    </div>

    <button
        id="loginBtn"
        class="login-btn"
        onclick="login()">
        Login
    </button>

    <p id="loading"></p>
    <p id="error"></p>

</div>

<script>

const API_URL =
"https://api.valarhr.com/user/login";

function togglePassword(){

    const password =
    document.getElementById("password");

    const button =
    document.getElementById("toggleBtn");

    if(password.type === "password"){

        password.type = "text";
        button.textContent = "Hide";

    }else{

        password.type = "password";
        button.textContent = "Show";
    }
}

document.addEventListener("keydown", function(e){

    if(e.key === "Enter"){
        login();
    }
});

async function login(){

    const email =
    document.getElementById("email").value.trim();

    const password =
    document.getElementById("password").value;

    const error =
    document.getElementById("error");

    const loading =
    document.getElementById("loading");

    const loginBtn =
    document.getElementById("loginBtn");

    error.textContent = "";

    if(!email || !password){

        error.textContent =
        "Please fill in all fields.";

        return;
    }

    loading.textContent = "Logging in...";
    loginBtn.disabled = true;

    try{

        const response = await fetch(API_URL,{
            method:"POST",
            headers:{
                "Content-Type":"application/json"
            },
            body:JSON.stringify({
                email:email,
                password:password
            })
        });

        const data = await response.json();

        loading.textContent = "";
        loginBtn.disabled = false;

        if(response.ok){

            if(data.token){
                localStorage.setItem(
                    "token",
                    data.token
                );
            }

            window.location.href = "home.html";

        }else{

            error.textContent =
            data.message ||
            "Invalid email or password.";
        }

    }catch(err){

        loading.textContent = "";
        loginBtn.disabled = false;

        error.textContent =
        "Unable to connect to server.";
    }
}
</script>

</body>
</html>