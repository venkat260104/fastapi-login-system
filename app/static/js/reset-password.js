
const resetPasswordForm = document.getElementById("resetPasswordForm");

resetPasswordForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    const newPassword = document.getElementById("newPassword").value;
    const confirmPassword = document.getElementById("confirmPassword").value;

    const message = document.getElementById("message");
    const button = document.getElementById("resetButton");

    // Check whether passwords match
    if (newPassword !== confirmPassword) {
        message.style.color = "red";
        message.textContent = "Passwords do not match!";
        return;
    }

    // Get reset token
    const resetToken = sessionStorage.getItem("reset_token");

    if (!resetToken) {
        message.style.color = "red";
        message.textContent = "Reset token missing. Please request a new password reset.";
        return;
    }

    button.disabled = true;
    button.textContent = "Resetting...";

    try {

        const response = await fetch("/reset-password", {
            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                reset_token: resetToken,
                new_password: newPassword
            })
        });

        const data = await response.json();

        if (response.ok) {

            message.style.color = "green";
            message.textContent = data.message || "Password reset successful!";

            sessionStorage.removeItem("reset_token");

            setTimeout(function() {
                window.location.href = "/login";
            }, 2000);

        } else {

            message.style.color = "red";
            message.textContent = data.detail || "Password reset failed.";

        }

    } catch (error) {

        message.style.color = "red";
        message.textContent = "Unable to connect to server.";

    } finally {

        button.disabled = false;
        button.textContent = "Reset Password";

    }

});
