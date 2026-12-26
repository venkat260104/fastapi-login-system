
const registerForm = document.getElementById("registerForm");

registerForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    const username = document.getElementById("username").value.trim();
    const email = document.getElementById("email").value.trim();
    const password = document.getElementById("password").value;

    const message = document.getElementById("message");
    const button = document.getElementById("registerButton");

    button.disabled = true;
    button.textContent = "Registering...";
    message.textContent = "";

    try {

        // Step 1: Register the user
        const response = await fetch("/register", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                username: username,
                email: email,
                password: password
            })
        });

        const data = await response.json();

        if (!response.ok) {

            message.style.color = "red";
            message.textContent = data.detail || "Registration failed";
            return;

        }

        // Step 2: Send OTP to registered email
        message.style.color = "blue";
        message.textContent = "Registration successful! Sending OTP...";

        const otpResponse = await fetch("/send-otp", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                email: email
            })
        });

        const otpData = await otpResponse.json();

        if (otpResponse.ok) {

            // Step 3: Redirect to OTP verification page
            message.style.color = "green";
            message.textContent = "OTP sent successfully! Redirecting...";

            setTimeout(function() {

                window.location.href =
                    "/verify-otp-page?email=" + encodeURIComponent(email);

            }, 1500);

        } else {

            message.style.color = "red";
            message.textContent = otpData.detail || "Unable to send OTP.";

        }

    } catch (error) {

        message.style.color = "red";
        message.textContent = "Unable to connect to server.";

    } finally {

        button.disabled = false;
        button.textContent = "Register";

    }

});
