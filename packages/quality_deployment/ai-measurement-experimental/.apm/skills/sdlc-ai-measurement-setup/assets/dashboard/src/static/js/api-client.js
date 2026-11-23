/**
 * API Client - Fetch wrapper for dashboard API calls
 * Same-origin only: URLs are built from a hardcoded relative API_BASE and
 * window.location.origin, never from user input or an external host.
 */

const API_BASE = '/api';

const ApiClient = {
    /**
     * Make a GET request to the API
     * @param {string} endpoint - API endpoint (e.g., '/repos')
     * @param {Object} params - Query parameters
     * @returns {Promise} - Response data
     */
    async get(endpoint, params = {}) {
        const url = new URL(API_BASE + endpoint, window.location.origin);
        Object.entries(params).forEach(([key, value]) => {
            if (value !== null && value !== undefined && value !== '') {
                url.searchParams.append(key, value);
            }
        });

        const response = await fetch(url);
        if (!response.ok) {
            throw new Error(`API error: ${response.status} ${response.statusText}`);
        }
        return response.json();
    },

    /**
     * Get list of repositories
     */
    async getRepos() {
        return this.get('/repos');
    },

    /**
     * Get aggregated summary metrics
     */
    async getSummary() {
        return this.get('/summary');
    },

    /**
     * Get summary for a specific repository
     * @param {string} repoName - Repository name
     */
    async getRepoSummary(repoName) {
        return this.get(`/repos/${encodeURIComponent(repoName)}/summary`);
    },

    /**
     * Get AI model usage statistics
     * @param {Object} options - Options { repo, limit }
     */
    async getModelUsage(options = {}) {
        return this.get('/models/usage', options);
    },

    /**
     * Get AI tool usage statistics
     * @param {Object} options - Options { repo, limit }
     */
    async getToolUsage(options = {}) {
        return this.get('/tools/usage', options);
    },

    /**
     * Get commits
     * @param {Object} options - Options { repo, ai_only, skip, limit }
     */
    async getCommits(options = {}) {
        return this.get('/commits', options);
    },

    /**
     * Get AI contribution time series
     * @param {Object} options - Options { repo, period }
     */
    async getContributionTimeseries(options = {}) {
        return this.get('/timeseries/contribution', options);
    },

    /**
     * Get AI contribution time series grouped by dimension
     * @param {Object} options - Options { repo, period, group_by }
     */
    async getContributionTimeseriesGrouped(options = {}) {
        return this.get('/timeseries/contribution/grouped', options);
    },

    /**
     * Get AI effectiveness time series
     * @param {Object} options - Options { repo, period }
     */
    async getEffectivenessTimeseries(options = {}) {
        return this.get('/timeseries/effectiveness', options);
    },

    /**
     * Get AI effectiveness time series grouped by dimension
     * @param {Object} options - Options { repo, period, group_by }
     */
    async getEffectivenessTimeseriesGrouped(options = {}) {
        return this.get('/timeseries/effectiveness/grouped', options);
    },

    /**
     * Get lines changed time series
     * @param {Object} options - Options { repo, period }
     */
    async getLinesTimeseries(options = {}) {
        return this.get('/timeseries/lines', options);
    },

    /**
     * Health check
     */
    async healthCheck() {
        return this.get('/health');
    },

    /**
     * Get distinct trailer values for dropdowns
     * @param {Object} options - Options { repo }
     */
    async getDistinctTrailerValues(options = {}) {
        return this.get('/trailers/distinct', options);
    }
};

// Make available globally
window.ApiClient = ApiClient;
