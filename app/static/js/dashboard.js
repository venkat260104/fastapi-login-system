
// Get saved JWT token
const token = sessionStorage.getItem("access_token");

// Get dashboard elements
const usernameElement = document.getElementById("username");
const emailElement = document.getElementById("userEmail");
const logoutButton = document.getElementById("logoutButton");

// Check whether token exists
if (!token) {
    window.location.href = "/login";
}

// Fetch logged-in user details
async function loadDashboard() {

    try {

        const response = await fetch("/dashboard", {
            method: "GET",
            headers: {
                "Authorization": `Bearer ${token}`
            }
        });

        const data = await response.json();

        if (response.ok) {

            usernameElement.textContent = "Hello, " + data.username;
            emailElement.textContent = data.email;

        } else {

            sessionStorage.clear();
            window.location.href = "/login";

        }

    } catch (error) {

        usernameElement.textContent = "Unable to load user details.";
        emailElement.textContent = "";

    }
}

// Logout functionality
logoutButton.addEventListener("click", async function () {

    try {

        await fetch("/logout", {
            method: "POST",
            headers: {
                "Authorization": `Bearer ${token}`
            }
        });

    } catch (error) {

        console.log("Logout request failed:", error);

    } finally {

        sessionStorage.clear();
        window.location.href = "/login";

    }

});

// Load dashboard
if (token) {
    loadDashboard();
}
