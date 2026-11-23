/**
 * Main Application - Dashboard initialization and data loading
 */

/**
 * Escape HTML special characters to prevent XSS when using innerHTML.
 */
function escapeHtml(str) {
    if (str == null) return '';
    return String(str)
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#039;');
}

const App = {
    // State
    selectedRepo: '',
    contributionGroupBy: '',  // '', 'business_value', or 'complexity'
    effectivenessGroupBy: '', // '', 'business_value', or 'complexity'
    commitsFilter: 'ai',      // 'ai' or 'all'
    charts: {},

    /**
     * Initialize the dashboard
     */
    async init() {
        console.log('Initializing AI Git Trailers Dashboard...');

        // Initialize charts
        this.initCharts();

        // Setup event listeners
        this.setupEventListeners();

        // Load initial data
        await this.loadData();
    },

    /**
     * Initialize all charts
     */
    initCharts() {
        AIContributionChart.init('contribution-chart');
        AIEffectivenessChart.init('effectiveness-chart');
        CodeDeltaChart.init('lines-chart');
        this.charts.modelUsage = UsageRankingChart.create('model-chart', 'AI Model Usage');
        this.charts.toolUsage = UsageRankingChart.create('tool-chart', 'AI Tool Usage');
    },

    /**
     * Setup event listeners
     */
    setupEventListeners() {
        const repoSelect = document.getElementById('repo-select');
        if (repoSelect) {
            repoSelect.addEventListener('change', (e) => {
                this.selectedRepo = e.target.value;
                this.loadData();
            });
        }

        // Theme toggle button
        const themeToggle = document.getElementById('theme-toggle');
        if (themeToggle) {
            themeToggle.addEventListener('click', () => {
                if (window.ThemeManager) {
                    ThemeManager.toggle();
                }
            });
        }

        // Contribution chart filter
        const contributionFilter = document.getElementById('contribution-filter');
        if (contributionFilter) {
            contributionFilter.addEventListener('change', (e) => {
                if (e.target.name === 'contribution-group') {
                    this.contributionGroupBy = e.target.value;
                    this.loadContributionChart();
                }
            });
        }

        // Effectiveness chart filter
        const effectivenessFilter = document.getElementById('effectiveness-filter');
        if (effectivenessFilter) {
            effectivenessFilter.addEventListener('change', (e) => {
                if (e.target.name === 'effectiveness-group') {
                    this.effectivenessGroupBy = e.target.value;
                    this.loadEffectivenessChart();
                }
            });
        }

        // Commits filter
        const commitsFilter = document.getElementById('commits-filter');
        if (commitsFilter) {
            commitsFilter.addEventListener('change', (e) => {
                if (e.target.name === 'commits-filter') {
                    this.commitsFilter = e.target.value;
                    this.loadCommits();
                }
            });
        }
    },

    /**
     * Load all data for the dashboard
     */
    async loadData() {
        try {
            // Load repos and populate dropdown
            await this.loadRepos();

            // Load data in parallel
            await Promise.all([
                this.loadSummary(),
                this.loadContributionChart(),
                this.loadEffectivenessChart(),
                this.loadLinesChart(),
                this.loadModelUsage(),
                this.loadToolUsage(),
                this.loadCommits()
            ]);
        } catch (error) {
            console.error('Error loading data:', error);
        }
    },

    /**
     * Load repository list
     */
    async loadRepos() {
        try {
            const repos = await ApiClient.getRepos();
            const select = document.getElementById('repo-select');
            if (!select) return;

            // Clear existing options (except first)
            while (select.options.length > 1) {
                select.remove(1);
            }

            // Add repo options
            repos.forEach(repo => {
                const option = document.createElement('option');
                option.value = repo;
                option.textContent = repo;
                if (repo === this.selectedRepo) {
                    option.selected = true;
                }
                select.appendChild(option);
            });
        } catch (error) {
            console.error('Error loading repos:', error);
        }
    },

    /**
     * Load summary statistics
     */
    async loadSummary() {
        try {
            const summary = this.selectedRepo
                ? await ApiClient.getRepoSummary(this.selectedRepo)
                : await ApiClient.getSummary();

            // Update cards
            // AI-Assisted Commits: show "X out of Y" format
            document.getElementById('ai-commits').textContent =
                `${summary.commits_with_ai_trailers.toLocaleString()} out of ${summary.total_commits.toLocaleString()}`;

            document.getElementById('ai-percentage').textContent =
                `${summary.ai_assisted_percentage?.toFixed(1) || 0}% of commits`;

            // AI-assisted code line changes: sum of all line changes * ai_contribution per commit
            document.getElementById('lines-changed').textContent =
                summary.ai_assisted_lines_changed.toLocaleString();
            const totalChanged = summary.total_lines_added + summary.total_lines_removed + 
                (summary.total_lines_changed || 0) + (summary.total_lines_reworked || 0);
            const aiLinesPercentage = totalChanged > 0 
                ? (summary.ai_assisted_lines_changed / totalChanged * 100).toFixed(1)
                : 0;
            document.getElementById('net-lines').textContent =
                `${aiLinesPercentage}% of code line changes`;

            // AI Rework card - show as percentage of (Added + Changed + Reworked)
            const totalReworked = summary.total_lines_reworked || 0;
            const totalAdded = summary.total_lines_added || 0;
            const linesChanged = summary.total_lines_changed || 0;
            const reworkDenominator = totalAdded + linesChanged + totalReworked;
            const reworkPercentage = reworkDenominator > 0
                ? (totalReworked / reworkDenominator * 100).toFixed(1)
                : 0;
            document.getElementById('ai-rework').textContent = `${reworkPercentage}%`;

            document.getElementById('avg-contribution').textContent =
                summary.avg_ai_code_contribution !== null
                    ? `${(summary.avg_ai_code_contribution * 100).toFixed(1)}%`
                    : 'N/A';
        } catch (error) {
            console.error('Error loading summary:', error);
        }
    },

    /**
     * Load AI contribution time series chart
     */
    async loadContributionChart() {
        try {
            if (this.contributionGroupBy) {
                // Load grouped data
                const result = await ApiClient.getContributionTimeseriesGrouped({
                    repo: this.selectedRepo,
                    period: 'week',
                    group_by: this.contributionGroupBy
                });

                if (result.data && Object.keys(result.data).length > 0) {
                    AIContributionChart.updateGrouped(result.data, this.contributionGroupBy);
                } else {
                    AIContributionChart.showEmpty();
                }
            } else {
                // Load single-line data
                const result = await ApiClient.getContributionTimeseries({
                    repo: this.selectedRepo,
                    period: 'week'
                });

                if (result.data && result.data.length > 0) {
                    AIContributionChart.update(result.data);
                } else {
                    AIContributionChart.showEmpty();
                }
            }
        } catch (error) {
            console.error('Error loading contribution chart:', error);
            AIContributionChart.showEmpty();
        }
    },

    /**
     * Load AI effectiveness time series chart
     */
    async loadEffectivenessChart() {
        try {
            if (this.effectivenessGroupBy) {
                // Load grouped data
                const result = await ApiClient.getEffectivenessTimeseriesGrouped({
                    repo: this.selectedRepo,
                    period: 'week',
                    group_by: this.effectivenessGroupBy
                });

                if (result.data && Object.keys(result.data).length > 0) {
                    AIEffectivenessChart.updateGrouped(result.data, this.effectivenessGroupBy);
                } else {
                    AIEffectivenessChart.showEmpty();
                }
            } else {
                // Load single-line data
                const result = await ApiClient.getEffectivenessTimeseries({
                    repo: this.selectedRepo,
                    period: 'week'
                });

                if (result.data && result.data.length > 0) {
                    AIEffectivenessChart.update(result.data);
                } else {
                    AIEffectivenessChart.showEmpty();
                }
            }
        } catch (error) {
            console.error('Error loading effectiveness chart:', error);
            AIEffectivenessChart.showEmpty();
        }
    },

    /**
     * Load lines changed time series chart
     */
    async loadLinesChart() {
        try {
            const result = await ApiClient.getLinesTimeseries({
                repo: this.selectedRepo,
                period: 'week'
            });

            if (result.data && result.data.length > 0) {
                CodeDeltaChart.update(result.data);
            } else {
                CodeDeltaChart.showEmpty();
            }
        } catch (error) {
            console.error('Error loading lines chart:', error);
            CodeDeltaChart.showEmpty();
        }
    },

    /**
     * Load AI model usage chart
     */
    async loadModelUsage() {
        try {
            const data = await ApiClient.getModelUsage({
                repo: this.selectedRepo,
                limit: 10
            });

            if (this.charts.modelUsage) {
                this.charts.modelUsage.update(data, 'model');
            }
        } catch (error) {
            console.error('Error loading model usage:', error);
            this.charts.modelUsage?.showEmpty();
        }
    },

    /**
     * Load AI tool usage chart
     */
    async loadToolUsage() {
        try {
            const data = await ApiClient.getToolUsage({
                repo: this.selectedRepo,
                limit: 10
            });

            if (this.charts.toolUsage) {
                this.charts.toolUsage.update(data, 'tool');
            }
        } catch (error) {
            console.error('Error loading tool usage:', error);
            this.charts.toolUsage?.showEmpty();
        }
    },

    /**
     * Load recent commits table
     */
    async loadCommits() {
        try {
            const result = await ApiClient.getCommits({
                repo: this.selectedRepo,
                ai_only: this.commitsFilter === 'ai',
                limit: 30
            });

            const tbody = document.querySelector('#commits-table tbody');
            if (!tbody) return;

            // Clear existing rows
            tbody.innerHTML = '';

            if (!result.data || result.data.length === 0) {
                const message = this.commitsFilter === 'ai' ? 'No AI-assisted commits found' : 'No commits found';
                tbody.innerHTML = `<tr><td colspan="10" class="text-muted" style="text-align:center">${message}</td></tr>`;
                return;
            }

            // Add rows
            result.data.forEach(commit => {
                const row = document.createElement('tr');

                // Format relative time
                const date = new Date(commit.commit_datetime);
                const relativeTime = this.formatRelativeTime(date);
                const timeDisplay = `<span title="${escapeHtml(date.toLocaleString())}">${escapeHtml(relativeTime)}</span>`;

                // Build commit URL if repo_url is available
                const commitUrl = commit.repo_url ? `${escapeHtml(commit.repo_url)}/commit/${escapeHtml(commit.commit_hash)}` : '#';

                // Truncate title to 40 characters
                const titleText = commit.commit_title || 'No title';
                const truncatedTitle = this.truncate(titleText, 40);
                const titleLink = commit.repo_url
                    ? `<a href="${escapeHtml(commitUrl)}" target="_blank" title="${escapeHtml(titleText)}">${escapeHtml(truncatedTitle)}</a>`
                    : `<span title="${escapeHtml(titleText)}">${escapeHtml(truncatedTitle)}</span>`;

                // Build repository link with GitHub icon
                const githubIcon = `<svg aria-hidden="true" focusable="false" class="octicon octicon-mark-github repo-icon" viewBox="0 0 24 24" width="20" height="20" fill="currentColor" style="vertical-align:text-bottom"><path d="M12 1C5.923 1 1 5.923 1 12c0 4.867 3.149 8.979 7.521 10.436.55.096.756-.233.756-.522 0-.262-.013-1.128-.013-2.049-2.764.509-3.479-.674-3.699-1.292-.124-.317-.66-1.293-1.127-1.554-.385-.207-.936-.715-.014-.729.866-.014 1.485.797 1.691 1.128.99 1.663 2.571 1.196 3.204.907.096-.715.385-1.196.701-1.471-2.448-.275-5.005-1.224-5.005-5.432 0-1.196.426-2.186 1.128-2.956-.111-.275-.496-1.402.11-2.915 0 0 .921-.288 3.024 1.128a10.193 10.193 0 0 1 2.75-.371c.936 0 1.871.123 2.75.371 2.104-1.43 3.025-1.128 3.025-1.128.605 1.513.221 2.64.111 2.915.701.77 1.127 1.747 1.127 2.956 0 4.222-2.571 5.157-5.019 5.432.399.344.743 1.004.743 2.035 0 1.471-.014 2.654-.014 3.025 0 .289.206.632.756.522C19.851 20.979 23 16.854 23 12c0-6.077-4.922-11-11-11Z"></path></svg>`;
                const repoIcon = commit.repo_url
                    ? `<a href="${escapeHtml(commit.repo_url)}" target="_blank" title="${escapeHtml(commit.repo_name)}" class="repo-link">${githubIcon}</a>`
                    : `<span title="${escapeHtml(commit.repo_name)}" class="repo-link">${githubIcon}</span>`;

                // Format AI contribution
                const contribStr = commit.ai_code_contribution !== null
                    ? `${(commit.ai_code_contribution * 100).toFixed(0)}%`
                    : '-';

                // Format AI effectiveness from trailer data
                const effectivenessStr = commit.feature_ai_effectiveness !== null
                    ? `${(commit.feature_ai_effectiveness * 100).toFixed(0)}%`
                    : '-';

                // Format business value with text label
                const businessValue = getBusinessValueLabel(commit.feature_business_value);

                // Format complexity with text label
                const complexity = getProblemComplexityLabel(commit.feature_problem_complexity);

                // Format tools - each on its own line
                const toolsStr = commit.ai_assist_tool && commit.ai_assist_tool.length > 0
                    ? commit.ai_assist_tool.map(t => escapeHtml(t)).join('\n')
                    : '-';

                // Format lines: 4 aligned sub-cells for +added -removed ~changed ↻reworked
                const linesChanged = commit.lines_changed || 0;
                const linesReworked = commit.lines_reworked || 0;
                const linesDisplay = `<span class="lines-grid">` +
                    `<span class="text-success">+${commit.lines_added}</span>` +
                    `<span class="text-danger">-${commit.lines_removed}</span>` +
                    `<span class="text-info">~${linesChanged}</span>` +
                    `<span class="text-warning">↻${linesReworked}</span>` +
                    `</span>`;

                // Edit button with pencil icon
                const editBtn = `<button class="edit-commit-btn" title="Edit AI metadata" type="button">
                    <svg viewBox="0 0 24 24" width="16" height="16">
                        <path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/>
                        <path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/>
                    </svg>
                </button>`;

                row.innerHTML = `
                    <td>${timeDisplay}</td>
                    <td style="text-align:center">${repoIcon}</td>
                    <td>${titleLink}</td>
                    <td>${linesDisplay}</td>
                    <td>${contribStr}</td>
                    <td>${effectivenessStr}</td>
                    <td>${businessValue}</td>
                    <td>${complexity}</td>
                    <td class="tools-cell">${toolsStr}</td>
                    <td class="edit-cell">${editBtn}</td>
                `;

                // Add click handler for edit button
                const editButton = row.querySelector('.edit-commit-btn');
                if (editButton) {
                    editButton.addEventListener('click', () => {
                        if (window.EditCommitModal) {
                            EditCommitModal.open(commit);
                        }
                    });
                }

                tbody.appendChild(row);
            });
        } catch (error) {
            console.error('Error loading commits:', error);
        }
    },

    /**
     * Format relative time (e.g., "2 hours ago", "3 days ago")
     */
    formatRelativeTime(date) {
        const now = new Date();
        const diffMs = now - date;
        const diffSec = Math.floor(diffMs / 1000);
        const diffMin = Math.floor(diffSec / 60);
        const diffHour = Math.floor(diffMin / 60);
        const diffDay = Math.floor(diffHour / 24);
        const diffWeek = Math.floor(diffDay / 7);
        const diffMonth = Math.floor(diffDay / 30);
        const diffYear = Math.floor(diffDay / 365);

        if (diffSec < 60) {
            return diffSec === 1 ? '1 second ago' : `${diffSec} seconds ago`;
        } else if (diffMin < 60) {
            return diffMin === 1 ? '1 minute ago' : `${diffMin} minutes ago`;
        } else if (diffHour < 24) {
            return diffHour === 1 ? '1 hour ago' : `${diffHour} hours ago`;
        } else if (diffDay < 7) {
            return diffDay === 1 ? '1 day ago' : `${diffDay} days ago`;
        } else if (diffWeek < 4) {
            return diffWeek === 1 ? '1 week ago' : `${diffWeek} weeks ago`;
        } else if (diffMonth < 12) {
            return diffMonth === 1 ? '1 month ago' : `${diffMonth} months ago`;
        } else {
            return diffYear === 1 ? '1 year ago' : `${diffYear} years ago`;
        }
    },

    /**
     * Truncate text with ellipsis
     */
    truncate(text, maxLength) {
        if (text.length <= maxLength) return text;
        return text.substring(0, maxLength - 3) + '...';
    }
};

// Initialize on DOM ready
document.addEventListener('DOMContentLoaded', () => {
    App.init();
});
