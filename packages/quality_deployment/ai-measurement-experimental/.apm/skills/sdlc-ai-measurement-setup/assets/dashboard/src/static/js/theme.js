/**
 * Theme Manager - Handles light/dark mode switching with persistence
 */

const ThemeManager = {
    STORAGE_KEY: 'theme',
    DARK: 'dark',
    LIGHT: 'light',

    /**
     * Initialize theme on page load
     */
    init() {
        const savedTheme = this.getSavedTheme();
        const systemTheme = this.getSystemTheme();
        const theme = savedTheme || systemTheme;
        
        this.applyTheme(theme, false); // Don't dispatch event on init
        this.setupSystemThemeListener();
    },

    /**
     * Get saved theme from localStorage
     * @returns {string|null}
     */
    getSavedTheme() {
        try {
            return localStorage.getItem(this.STORAGE_KEY);
        } catch (e) {
            console.warn('Could not access localStorage:', e);
            return null;
        }
    },

    /**
     * Save theme preference to localStorage
     * @param {string} theme
     */
    saveTheme(theme) {
        try {
            localStorage.setItem(this.STORAGE_KEY, theme);
        } catch (e) {
            console.warn('Could not save to localStorage:', e);
        }
    },

    /**
     * Get system preferred color scheme
     * @returns {string}
     */
    getSystemTheme() {
        if (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) {
            return this.DARK;
        }
        return this.LIGHT;
    },

    /**
     * Listen for system theme changes
     */
    setupSystemThemeListener() {
        if (!window.matchMedia) return;

        window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', (e) => {
            // Only auto-switch if user hasn't set a preference
            if (!this.getSavedTheme()) {
                this.applyTheme(e.matches ? this.DARK : this.LIGHT, true);
            }
        });
    },

    /**
     * Get current theme
     * @returns {string}
     */
    getCurrentTheme() {
        return document.documentElement.getAttribute('data-theme') || this.LIGHT;
    },

    /**
     * Apply a theme
     * @param {string} theme - 'light' or 'dark'
     * @param {boolean} dispatchEvent - Whether to dispatch theme-changed event
     */
    applyTheme(theme, dispatchEvent = true) {
        document.documentElement.setAttribute('data-theme', theme);
        
        if (dispatchEvent) {
            window.dispatchEvent(new CustomEvent('theme-changed', { 
                detail: { theme } 
            }));
        }
    },

    /**
     * Toggle between light and dark themes
     */
    toggle() {
        const current = this.getCurrentTheme();
        const newTheme = current === this.DARK ? this.LIGHT : this.DARK;
        
        this.applyTheme(newTheme, true);
        this.saveTheme(newTheme);
    },

    /**
     * Get a CSS variable value from the current theme
     * @param {string} varName - CSS variable name (e.g., '--color-primary')
     * @returns {string}
     */
    getThemeColor(varName) {
        return getComputedStyle(document.documentElement)
            .getPropertyValue(varName).trim();
    }
};

// Initialize on script load (runs before DOM ready)
// Set theme immediately to prevent flash
(function() {
    try {
        const saved = localStorage.getItem('theme');
        const system = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
        document.documentElement.setAttribute('data-theme', saved || system);
    } catch (e) {
        // localStorage may be unavailable in privacy modes — fall back to system theme
        const system = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
        document.documentElement.setAttribute('data-theme', system);
    }
})();

// Full init on DOM ready
document.addEventListener('DOMContentLoaded', () => {
    ThemeManager.init();
});

// Make available globally
window.ThemeManager = ThemeManager;
