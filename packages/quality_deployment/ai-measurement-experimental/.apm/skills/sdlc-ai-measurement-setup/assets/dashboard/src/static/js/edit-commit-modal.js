/**
 * Edit Commit Modal - Edit AI metadata for commits
 */

const EditCommitModal = {
    modal: null,
    closeBtn: null,
    closeBtnFooter: null,
    copyBtn: null,
    currentCommit: null,
    distinctValues: null,

    // Form elements
    form: {
        commitInfo: null,
        aiContribution: null,
        aiContributionValue: null,
        aiEffectiveness: null,
        aiEffectivenessValue: null,
        businessValue: null,
        problemComplexity: null,
        aiModels: null,
        aiTools: null,
        harnessComponents: null,
        gitCommand: null
    },

    /**
     * Initialize the modal
     */
    init() {
        this.modal = document.getElementById('edit-commit-modal');
        this.closeBtn = document.getElementById('edit-modal-close');
        this.closeBtnFooter = document.getElementById('edit-modal-close-footer');
        this.copyBtn = document.getElementById('edit-modal-copy');

        if (!this.modal) {
            console.warn('Edit commit modal not found');
            return;
        }

        // Get form elements
        this.form.commitInfo = document.getElementById('edit-commit-info');
        this.form.aiContribution = document.getElementById('edit-ai-contribution');
        this.form.aiContributionValue = document.getElementById('edit-ai-contribution-value');
        this.form.aiEffectiveness = document.getElementById('edit-ai-effectiveness');
        this.form.aiEffectivenessValue = document.getElementById('edit-ai-effectiveness-value');
        this.form.businessValue = document.getElementById('edit-business-value');
        this.form.problemComplexity = document.getElementById('edit-problem-complexity');
        this.form.aiModels = document.getElementById('edit-ai-models');
        this.form.aiTools = document.getElementById('edit-ai-tools');
        this.form.harnessComponents = document.getElementById('edit-harness-components');
        this.form.gitCommand = document.getElementById('edit-git-command');

        this.setupEventListeners();
    },

    /**
     * Setup event listeners
     */
    setupEventListeners() {
        // Close button (X)
        if (this.closeBtn) {
            this.closeBtn.addEventListener('click', () => this.close());
        }

        // Close button (footer)
        if (this.closeBtnFooter) {
            this.closeBtnFooter.addEventListener('click', () => this.close());
        }

        // ESC key
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape' && this.modal && this.modal.classList.contains('active')) {
                this.close();
            }
        });

        // Click outside to close
        if (this.modal) {
            this.modal.addEventListener('click', (e) => {
                if (e.target === this.modal) {
                    this.close();
                }
            });
        }

        // Copy button
        if (this.copyBtn) {
            this.copyBtn.addEventListener('click', () => this.copyToClipboard());
        }

        // Slider input handlers
        if (this.form.aiContribution) {
            this.form.aiContribution.addEventListener('input', () => {
                this.updateSliderDisplay('aiContribution');
                this.updateGitCommand();
            });
        }

        if (this.form.aiEffectiveness) {
            this.form.aiEffectiveness.addEventListener('input', () => {
                this.updateSliderDisplay('aiEffectiveness');
                this.updateGitCommand();
            });
        }

        // Dropdown change handlers
        ['businessValue', 'problemComplexity', 'aiModels', 'aiTools', 'harnessComponents'].forEach(field => {
            if (this.form[field]) {
                this.form[field].addEventListener('change', () => this.updateGitCommand());
            }
        });
    },

    /**
     * Update slider display value
     * @param {string} field - 'aiContribution' or 'aiEffectiveness'
     */
    updateSliderDisplay(field) {
        const slider = this.form[field];
        const valueEl = this.form[field + 'Value'];
        if (!slider || !valueEl) return;

        const value = parseFloat(slider.value);
        const percentage = Math.round(value * 100);
        const label = field === 'aiContribution' 
            ? getAIContributionLabel(value)
            : getAIEffectivenessLabel(value);
        valueEl.textContent = `${percentage}% - ${label}`;
    },

    /**
     * Open modal with commit data
     * @param {Object} commit - Commit data object
     */
    async open(commit) {
        this.currentCommit = commit;

        // Show modal
        this.modal.classList.add('active');
        document.body.classList.add('modal-open');

        // Display commit info as clickable link
        const shortHash = commit.commit_hash.substring(0, 7);
        const title = commit.commit_title || 'No title';
        this.form.commitInfo.textContent = `${shortHash} - ${title}`;
        if (commit.repo_url) {
            this.form.commitInfo.href = `${commit.repo_url}/commit/${commit.commit_hash}`;
        } else {
            this.form.commitInfo.removeAttribute('href');
        }

        // Fetch distinct values for dropdowns
        await this.loadDistinctValues();

        // Populate form fields
        this.populateForm(commit);

        // Update git command
        this.updateGitCommand();

        // Focus close button for accessibility
        if (this.closeBtn) {
            this.closeBtn.focus();
        }
    },

    /**
     * Load distinct trailer values for dropdowns
     */
    async loadDistinctValues() {
        try {
            const repo = App.selectedRepo || null;
            this.distinctValues = await ApiClient.getDistinctTrailerValues({ repo });
        } catch (error) {
            console.error('Error loading distinct values:', error);
            this.distinctValues = {
                ai_model_usage: [],
                ai_assist_tool: [],
                ai_harness_component: []
            };
        }

        // Populate multi-select dropdowns
        this.populateMultiSelect(this.form.aiModels, this.distinctValues.ai_model_usage);
        this.populateMultiSelect(this.form.aiTools, this.distinctValues.ai_assist_tool);
        this.populateMultiSelect(this.form.harnessComponents, this.distinctValues.ai_harness_component);

        // Populate business value dropdown
        this.populateSelect(this.form.businessValue, getBusinessValueOptions());

        // Populate problem complexity dropdown
        this.populateSelect(this.form.problemComplexity, getProblemComplexityOptions());
    },

    /**
     * Populate a select dropdown with options
     * @param {HTMLSelectElement} select - Select element
     * @param {Array} options - Array of {value, label} objects
     */
    populateSelect(select, options) {
        if (!select) return;
        
        // Keep first option (placeholder)
        const placeholder = select.options[0];
        select.innerHTML = '';
        if (placeholder) {
            select.appendChild(placeholder);
        }

        options.forEach(opt => {
            const option = document.createElement('option');
            option.value = opt.value;
            option.textContent = opt.label;
            select.appendChild(option);
        });
    },

    /**
     * Populate a multi-select dropdown
     * @param {HTMLSelectElement} select - Select element
     * @param {Array} values - Array of string values
     */
    populateMultiSelect(select, values) {
        if (!select) return;
        select.innerHTML = '';

        values.forEach(value => {
            const option = document.createElement('option');
            option.value = value;
            option.textContent = value;
            select.appendChild(option);
        });
    },

    /**
     * Populate form fields from commit data
     * @param {Object} commit - Commit data
     */
    populateForm(commit) {
        // Sliders
        const contribution = commit.ai_code_contribution !== null ? commit.ai_code_contribution : 0;
        this.form.aiContribution.value = contribution;
        this.updateSliderDisplay('aiContribution');

        const effectiveness = commit.feature_ai_effectiveness !== null ? commit.feature_ai_effectiveness : 0;
        this.form.aiEffectiveness.value = effectiveness;
        this.updateSliderDisplay('aiEffectiveness');

        // Dropdowns
        if (commit.feature_business_value !== null) {
            this.form.businessValue.value = commit.feature_business_value;
        } else {
            this.form.businessValue.selectedIndex = 0;
        }

        if (commit.feature_problem_complexity !== null) {
            this.form.problemComplexity.value = commit.feature_problem_complexity;
        } else {
            this.form.problemComplexity.selectedIndex = 0;
        }

        // Multi-selects
        this.setMultiSelectValues(this.form.aiModels, commit.ai_model_usage || []);
        this.setMultiSelectValues(this.form.aiTools, commit.ai_assist_tool || []);
        this.setMultiSelectValues(this.form.harnessComponents, commit.ai_harness_component || []);
    },

    /**
     * Set selected values in a multi-select
     * @param {HTMLSelectElement} select - Select element
     * @param {Array} values - Array of values to select
     */
    setMultiSelectValues(select, values) {
        if (!select) return;
        
        Array.from(select.options).forEach(option => {
            option.selected = values.includes(option.value);
        });
    },

    /**
     * Get selected values from a multi-select
     * @param {HTMLSelectElement} select - Select element
     * @returns {Array} Array of selected values
     */
    getMultiSelectValues(select) {
        if (!select) return [];
        return Array.from(select.selectedOptions).map(opt => opt.value);
    },

    /**
     * Determine if commit has existing trailers
     * @param {Object} commit - Commit data
     * @returns {boolean} True if commit has any trailer data
     */
    hasExistingTrailers(commit) {
        return (
            commit.ai_code_contribution !== null ||
            commit.feature_ai_effectiveness !== null ||
            commit.feature_business_value !== null ||
            commit.feature_problem_complexity !== null ||
            (commit.ai_model_usage && commit.ai_model_usage.length > 0) ||
            (commit.ai_assist_tool && commit.ai_assist_tool.length > 0) ||
            (commit.ai_harness_component && commit.ai_harness_component.length > 0)
        );
    },

    /**
     * Update the git command textarea
     */
    updateGitCommand() {
        if (!this.form.gitCommand || !this.currentCommit) return;

        const commit = this.currentCommit;
        const hasExisting = this.hasExistingTrailers(commit);

        // Build trailer lines
        const trailers = [];

        // AI models (multi-value)
        const models = this.getMultiSelectValues(this.form.aiModels);
        models.forEach(model => {
            trailers.push(`AI-model-usage: ${model}`);
        });

        // AI tools (multi-value)
        const tools = this.getMultiSelectValues(this.form.aiTools);
        tools.forEach(tool => {
            trailers.push(`AI-assist-tool: ${tool}`);
        });

        // Harness components (multi-value)
        const components = this.getMultiSelectValues(this.form.harnessComponents);
        components.forEach(comp => {
            trailers.push(`AI-harness-component-usage: ${comp}`);
        });

        // AI contribution
        const contribution = parseFloat(this.form.aiContribution.value);
        trailers.push(`AI-code-contribution: ${contribution.toFixed(2)}`);

        // AI effectiveness
        const effectiveness = parseFloat(this.form.aiEffectiveness.value);
        trailers.push(`Feature-AI-effectiveness: ${effectiveness.toFixed(2)}`);

        // Business value
        const businessValue = this.form.businessValue.value;
        if (businessValue) {
            trailers.push(`Feature-business-value: ${businessValue}`);
        }

        // Problem complexity
        const complexity = this.form.problemComplexity.value;
        if (complexity) {
            trailers.push(`Feature-problem-complexity: ${complexity}`);
        }

        // Build the command
        const noteContent = trailers.join('\\n');
        const commitHash = commit.commit_hash;

        let command = '';
        if (hasExisting) {
            command += `git notes add -f -m "${noteContent}" ${commitHash}\n`;
        } else {
            command += `git notes add -m "${noteContent}" ${commitHash}\n`;
        }
        command += `\ngit push origin refs/notes/commits`;

        this.form.gitCommand.value = command;
    },

    /**
     * Copy git command to clipboard
     */
    async copyToClipboard() {
        if (!this.form.gitCommand) return;

        try {
            await navigator.clipboard.writeText(this.form.gitCommand.value);
            
            // Visual feedback
            this.copyBtn.classList.add('copied');
            const originalTitle = this.copyBtn.getAttribute('title');
            this.copyBtn.setAttribute('title', 'Copied!');
            
            setTimeout(() => {
                this.copyBtn.classList.remove('copied');
                this.copyBtn.setAttribute('title', originalTitle);
            }, 2000);
        } catch (error) {
            console.error('Failed to copy:', error);
            // Fallback: select the text
            this.form.gitCommand.select();
        }
    },

    /**
     * Close the modal
     */
    close() {
        if (this.modal) {
            this.modal.classList.remove('active');
        }
        document.body.classList.remove('modal-open');
        this.currentCommit = null;
    }
};

// Initialize on DOM ready
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => EditCommitModal.init());
} else {
    EditCommitModal.init();
}

// Make available globally
window.EditCommitModal = EditCommitModal;
