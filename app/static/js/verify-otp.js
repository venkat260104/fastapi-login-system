
const verifyOTPForm = document.getElementById("verifyOTPForm");

// Get email from the URL, if provided
const urlParams = new URLSearchParams(window.location.search);
const emailFromURL = urlParams.get("email");

if (emailFromURL) {
    document.getElementById("email").value = emailFromURL;
}

verifyOTPForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    const email = document.getElementById("email").value;
    const otp = document.getElementById("otp").value;

    const message = document.getElementById("message");
    const button = document.getElementById("verifyButton");

    button.disabled = true;
    button.textContent = "Verifying...";

    try {

        const response = await fetch("/verify-otp", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                email: email,
                otp: otp
            })
        });

        const data = await response.json();

        if (response.ok) {

            message.style.color = "green";
            message.textContent = "Email verified successfully! Redirecting to login...";

            setTimeout(function() {
                window.location.href = "/login";
            }, 2000);

        } else {

            message.style.color = "red";
            message.textContent = data.detail || "OTP verification failed.";

        }

    } catch (error) {

        message.style.color = "red";
        message.textContent = "Unable to connect to server.";

    } finally {

        button.disabled = false;
        button.textContent = "Verify OTP";

    }

});

