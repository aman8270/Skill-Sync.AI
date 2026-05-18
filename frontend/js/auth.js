async function signup() {
    let btn = document.getElementById("signupBtn");

    btn.innerHTML = '<div class="spinner"></div>';
    btn.disabled = true;

    let name = document.getElementById("name").value;
    let email = document.getElementById("email").value;
    let password = document.getElementById("password").value;

    // 🔥 IMPORTANT (NEW)
    let role = document.getElementById("role").value;

    try {
        let res = await fetch("http://127.0.0.1:5000/signup", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({
                name: name,
                email: email,
                password: password,
                role: role   // 🔥 SEND ROLE TO BACKEND
            })
        });

        let data = await res.json();

        if (data.message) {
            alert("Signup successful! Please login.");
            window.location.href = "login.html";
        } else if (data.error) {
            alert(data.error);
        }

    } catch (error) {
        btn.innerHTML = "Error";
        btn.disabled = false;
    }
}


async function login() {
    let email = document.getElementById("email").value;
    let password = document.getElementById("password").value;

    try {
        let res = await fetch("http://127.0.0.1:5000/login", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({ email, password })
        });

        let data = await res.json();

        if (data.token) {

            // 🔥 STORE TOKEN + ROLE
            localStorage.setItem("token", data.token);
            localStorage.setItem("role", data.role);

            // 🔥 ROLE-BASED REDIRECT
            if (data.role === "hr") {
                window.location.href = "hr_dashboard.html";
            } else {
                window.location.href = "dashboard.html";
            }

        } else {
            alert(data.error);
        }

    } catch (error) {
        alert("Login failed");
    }
}