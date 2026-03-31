/* =========================================================
   ENERGY TRACK - MAIN UI LOGIC
   Handles Sidebar, Dropdowns, Theme Toggle, and Navigation
   ========================================================= */

document.addEventListener('DOMContentLoaded', () => {

    // --- 1. MOBILE SIDEBAR LOGIC ---
    const sidebar = document.getElementById('sidebar');
    const hamburgerBtn = document.getElementById('hamburger-btn');
    const closeSidebarBtn = document.getElementById('close-sidebar-btn');

    // Open sidebar on mobile
    if (hamburgerBtn && sidebar) {
        hamburgerBtn.addEventListener('click', () => {
            sidebar.classList.add('active');
        });
    }

    // Close sidebar on mobile
    if (closeSidebarBtn && sidebar) {
        closeSidebarBtn.addEventListener('click', () => {
            sidebar.classList.remove('active');
        });
    }

    // Close sidebar if user clicks outside of it on mobile
    document.addEventListener('click', (e) => {
        if (window.innerWidth <= 768 && sidebar && sidebar.classList.contains('active')) {
            if (!sidebar.contains(e.target) && !hamburgerBtn.contains(e.target)) {
                sidebar.classList.remove('active');
            }
        }
    });


    // --- 2. SETTINGS DROPDOWN LOGIC ---
    const settingsToggle = document.getElementById('settings-toggle');
    const settingsMenu = document.getElementById('settings-menu');
    const caretIcon = settingsToggle ? settingsToggle.querySelector('.caret') : null;

    if (settingsToggle && settingsMenu) {
        settingsToggle.addEventListener('click', (e) => {
            e.preventDefault(); // Prevent page jump
            settingsMenu.classList.toggle('open');
            
            // Rotate the caret arrow
            if (caretIcon) {
                if (settingsMenu.classList.contains('open')) {
                    caretIcon.style.transform = 'rotate(180deg)';
                } else {
                    caretIcon.style.transform = 'rotate(0deg)';
                }
            }
        });
    }


    // --- 3. THEME TOGGLE (DARK / LIGHT MODE) ---
    const themeToggle = document.getElementById('theme-toggle');
    const body = document.body;

    // Check LocalStorage for saved theme preference
    const savedTheme = localStorage.getItem('energyTrackTheme');
    if (savedTheme) {
        body.className = savedTheme; // Apply saved theme on load
    }

    if (themeToggle) {
        themeToggle.addEventListener('click', (e) => {
            e.preventDefault();
            
            // Toggle classes
            if (body.classList.contains('light-mode')) {
                body.classList.remove('light-mode');
                body.classList.add('dark-mode');
                localStorage.setItem('energyTrackTheme', 'dark-mode');
            } else {
                body.classList.remove('dark-mode');
                body.classList.add('light-mode');
                localStorage.setItem('energyTrackTheme', 'light-mode');
            }

            // Note: To fully implement dark mode visually, you would just add 
            // .dark-mode overrides to your CSS variables in style.css!
        });
    }


    // --- 4. ACTIVE NAVIGATION HIGHLIGHT ---
    // Automatically highlights the menu item for the current page
    const currentLocation = window.location.href;
    const navItems = document.querySelectorAll('.nav-links .nav-item');

    navItems.forEach(item => {
        // Exclude the settings toggle from getting the active class permanently
        if (item.id !== 'settings-toggle' && item.href === currentLocation) {
            item.classList.add('active');
        }
    });

});