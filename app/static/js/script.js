
const loginForm = document.getElementById("loginForm");

loginForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    const email = document.getElementById("email").value;
    const password = document.getElementById("password").value;
    const message = document.getElementById("message");
    const loginButton = document.getElementById("loginButton");

    loginButton.disabled = true;
    loginButton.textContent = "Logging in...";
    message.textContent = "";

    try {

        const response = await fetch("/login", {
            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                email: email,
                password: password
            })
        });

        const data = await response.json();

        if (response.ok) {

            // Save JWT token in browser session
            sessionStorage.setItem(
                "access_token",
                data.access_token
            );

            sessionStorage.setItem(
                "username",
                data.username
            );

            message.style.color = "green";
            message.textContent = "Login successful!";

            // Redirect to dashboard
            window.location.href = "/dashboard-page";

        } else {

            message.style.color = "red";
            message.textContent = data.detail || "Login failed";

        }

    } catch (error) {

        message.style.color = "red";
        message.textContent = "Unable to connect to server.";

    }

    loginButton.disabled = false;
    loginButton.textContent = "Login";

});
