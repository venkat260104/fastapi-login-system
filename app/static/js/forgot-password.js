
const forgotPasswordForm = document.getElementById("forgotPasswordForm");

forgotPasswordForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    const email = document.getElementById("email").value.trim();

    const message = document.getElementById("message");
    const button = document.getElementById("forgotButton");

    button.disabled = true;
    button.textContent = "Processing...";

    try {

        const response = await fetch("/forgot-password", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                email: email
            })
        });

        const data = await response.json();

        if (response.ok && data.reset_token) {

            sessionStorage.setItem("reset_token", data.reset_token);

            message.style.color = "green";
            message.textContent = "Reset request successful! Redirecting...";

            setTimeout(function() {
                window.location.href = "/reset-password-page";
            }, 1500);

        } else {

            message.style.color = "red";
            message.textContent = data.detail || "Password reset failed.";

        }

    } catch (error) {

        message.style.color = "red";
        message.textContent = "Unable to connect to server.";

    } finally {

        button.disabled = false;
        button.textContent = "Send Reset Link";

    }

});
