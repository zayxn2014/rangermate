/**
 * RangerMate Shared Functions
 * Multi-Theme System Engine
 */

/**
 * Applies the selected theme to the document and the iframe.
 * @param {string} theme - The theme to apply ('dark', 'light', 'emerald', 'cyberpunk', 'sand').
 * @param {HTMLElement} [frame] - Optional iframe element to apply the theme to.
 */
function applyTheme(theme, frame) {
    if (!theme) theme = 'dark';
    
    document.documentElement.dataset.theme = theme;
    document.body.dataset.theme = theme;
    localStorage.setItem('rangermate_theme', theme);

    // Update active class on dropdown options if dropdown exists
    document.querySelectorAll('.theme-option').forEach(opt => {
        if (opt.dataset.themeVal === theme) {
            opt.classList.add('active');
        } else {
            opt.classList.remove('active');
        }
    });

    // Update quick toggle button icon if simple toggle button is present
    const themeBtn = document.getElementById('theme-toggle-btn');
    if (themeBtn) {
        const moonIcon = themeBtn.querySelector('.fa-moon, .moon-icon');
        const sunIcon = themeBtn.querySelector('.fa-sun, .sun-icon');
        if (moonIcon) moonIcon.style.display = (theme === 'dark' || theme === 'cyberpunk' || theme === 'emerald') ? 'none' : 'block';
        if (sunIcon) sunIcon.style.display = (theme === 'dark' || theme === 'cyberpunk' || theme === 'emerald') ? 'block' : 'none';
    }

    // Apply to iframe if present
    const targetFrame = frame || document.getElementById('frame');
    if (targetFrame) {
        try {
            const iframeDoc = targetFrame.contentDocument || targetFrame.contentWindow.document;
            if (iframeDoc && iframeDoc.body) {
                iframeDoc.documentElement.dataset.theme = theme;
                iframeDoc.body.dataset.theme = theme;
            }
        } catch (e) {
            // Ignore potential cross-origin frame access
        }
    }

    // Re-render Lucide icons if available
    if (typeof lucide !== 'undefined') {
        lucide.createIcons();
    }
}

/**
 * Toggles theme dropdown visibility
 */
function toggleThemeDropdown(e) {
    if (e) e.stopPropagation();
    const menu = document.getElementById('theme-dropdown-menu');
    if (menu) {
        menu.classList.toggle('show');
    }
}

// Close dropdown on outside click
document.addEventListener('click', (e) => {
    const menu = document.getElementById('theme-dropdown-menu');
    const btn = document.getElementById('theme-picker-btn');
    if (menu && menu.classList.contains('show') && btn && !btn.contains(e.target) && !menu.contains(e.target)) {
        menu.classList.remove('show');
    }
});