/* =========================================================
   ENERGY TRACK - LOGIN & REGISTRATION LOGIC
   Handles: Sliding Panels, Password Toggling, and API Calls
   ========================================================= */

document.addEventListener('DOMContentLoaded', () => {
    const container = document.getElementById('container');
    const signUpButton = document.getElementById('signUpButton');
    const signInButton = document.getElementById('signInButton');
    const signUpForm = document.getElementById('signUpForm');
    const signInForm = document.getElementById('signInForm');

    // --- 1. SLIDING PANEL TOGGLE ---
    if (signUpButton && signInButton && container) {
        signUpButton.addEventListener('click', () => {
            container.classList.add("right-panel-active");
        });

        signInButton.addEventListener('click', () => {
            container.classList.remove("right-panel-active");
        });
    }

    // --- 2. PASSWORD VISIBILITY TOGGLE (FIXED LOGIC) ---
    const setupToggle = (inputId, iconId) => {
        const input = document.getElementById(inputId);
        const icon = document.getElementById(iconId);
        
        if (input && icon) {
            // Initial state: ensure it starts with the slashed eye
            icon.classList.add('fa-eye-slash');
            icon.classList.add('fa-eye-slash');

            icon.addEventListener('click', () => {
                const isPassword = input.getAttribute('type') === 'password';
                
                if (isPassword) {
                    // ACTION: Show the password text
                    input.setAttribute('type', 'text');
                    // UI: Show the open eye (meaning "I can see")
                    icon.classList.remove('fa-eye-slash');
                    icon.classList.add('fa-eye');
                } else {
                    // ACTION: Hide the password (dots)
                    input.setAttribute('type', 'password');
                    // UI: Show the slashed eye (meaning "Hidden")
                    icon.classList.remove('fa-eye');
                    icon.classList.add('fa-eye-slash');
                }
            });
        }
    };

    // Initialize for your specific HTML IDs
// Ensure these IDs match the HTML IDs exactly!
setupToggle('signUpPassword', 'toggleSignUpPassword');
setupToggle('confirmPassword', 'toggleConfirmPassword');
setupToggle('signInPassword', 'toggleSignInPassword');

    // --- 3. UI MESSAGE HELPER ---
    const showMsg = (id, text, isErr = true) => {
        const el = document.getElementById(id);
        if (el) {
            el.innerText = text;
            el.className = isErr ? 'message error' : 'message success';
            el.style.display = 'block';
        }
    };

    // --- 4. SIGN UP API CALL ---
    if (signUpForm) {
        signUpForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            
            // Getting values from the correct IDs
            const username = document.getElementById('username').value;
            const password = document.getElementById('signUpPassword').value;
            const confirm = document.getElementById('confirmPassword').value;

            if (password !== confirm) {
                showMsg('passwordMessage', "Passwords do not match.");
                return;
            }

            try {
                const res = await fetch('/api/register', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ username, password })
                });
                
                const data = await res.json();

                if (res.ok) {
                    showMsg('passwordMessage', "Account created! Redirecting...", false);
                    setTimeout(() => window.location.href = data.redirect, 1000);
                } else {
                    showMsg('passwordMessage', data.message || "Registration failed.");
                }
            } catch (err) {
                showMsg('passwordMessage', "Connection Failed. Is the Flask server thread running?");
            }
        });
    }

    // --- 5. SIGN IN API CALL ---
    if (signInForm) {
        signInForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const username = document.getElementById('signInUsername').value;
            const password = document.getElementById('signInPassword').value;

            try {
                const res = await fetch('/api/login', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ username, password })
                });
                
                const data = await res.json();

                if (res.ok) {
                    window.location.href = data.redirect;
                } else {
                    showMsg('signInMessage', data.message || "Invalid credentials.");
                }
            } catch (err) {
                showMsg('signInMessage', "Connection Failed. Check terminal for errors.");
            }
        });
    }
});