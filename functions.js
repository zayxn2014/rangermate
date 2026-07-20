/**
 * RangerMate Shared Functions
 * This file contains common JavaScript logic used across different layouts.
 */

/**
 * Applies the selected theme (dark/light) to the document and the iframe.
 * @param {string} theme - The theme to apply ('dark' or 'light').
 * @param {HTMLElement} frame - The iframe element to apply the theme to.
 */
function applyTheme(theme, frame) {
    const themeBtn = document.getElementById('theme-toggle-btn');
    if (!themeBtn) return;

    const moonIcon = themeBtn.querySelector('.fa-moon, .moon-icon');
    const sunIcon = themeBtn.querySelector('.fa-sun, .sun-icon');

    document.body.dataset.theme = theme;
    if (moonIcon) moonIcon.style.display = theme === 'dark' ? 'none' : 'block';
    if (sunIcon) sunIcon.style.display = theme === 'dark' ? 'block' : 'none';
    localStorage.setItem('rangermate_theme', theme);

    // Apply to iframe
    try {
        const iframeDoc = frame.contentDocument || frame.contentWindow.document;
        iframeDoc.body.dataset.theme = theme;
    } catch (e) {
        // This might fail on cross-origin, but our pages are same-origin.
    }

    // Re-render icons if lucide is used
    if (typeof lucide !== 'undefined') {
        lucide.createIcons();
    }
}