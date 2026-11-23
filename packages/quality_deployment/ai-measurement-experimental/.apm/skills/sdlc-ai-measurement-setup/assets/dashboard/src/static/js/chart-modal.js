/**
 * Chart Modal - Fullscreen view for all charts
 */

const ChartModal = {
    modal: null,
    modalTitle: null,
    modalChart: null,
    closeBtn: null,
    currentChartId: null,
    currentChartTitle: null,
    modalChartInstance: null,

    /**
     * Initialize the modal
     */
    init() {
        this.modal = document.getElementById('chart-modal');
        this.modalTitle = document.getElementById('modal-title');
        this.modalChart = document.getElementById('modal-chart');
        this.closeBtn = document.getElementById('modal-close');

        if (!this.modal || !this.modalTitle || !this.modalChart || !this.closeBtn) {
            console.warn('Chart modal elements not found');
            return;
        }

        // Add event listeners for all expand buttons
        document.querySelectorAll('.chart-expand-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const chartId = btn.dataset.chart;
                const chartTitle = btn.dataset.title;
                this.open(chartId, chartTitle);
            });
        });

        // Close button
        this.closeBtn.addEventListener('click', () => this.close());

        // ESC key
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape' && this.modal.classList.contains('active')) {
                this.close();
            }
        });

        // Click outside to close
        this.modal.addEventListener('click', (e) => {
            if (e.target === this.modal) {
                this.close();
            }
        });

        // Handle window resize
        window.addEventListener('resize', () => {
            if (this.modalChartInstance) {
                this.modalChartInstance.resize();
            }
        });
    },

    /**
     * Open modal with a chart
     * @param {string} chartId - ID of the chart element
     * @param {string} chartTitle - Title of the chart
     */
    open(chartId, chartTitle) {
        this.currentChartId = chartId;
        this.currentChartTitle = chartTitle;
        this.modalTitle.textContent = chartTitle;

        // Show modal
        this.modal.classList.add('active');
        document.body.classList.add('modal-open');

        // Initialize or reuse chart instance
        if (!this.modalChartInstance) {
            this.modalChartInstance = echarts.init(this.modalChart);
        }

        // Clone the chart configuration from the original
        const originalChart = this.getOriginalChartInstance(chartId);
        if (originalChart) {
            const option = originalChart.getOption();
            this.modalChartInstance.setOption(option, true);
            
            // Resize to fit modal
            setTimeout(() => {
                this.modalChartInstance.resize();
            }, 100);
        }

        // Focus close button for accessibility
        this.closeBtn.focus();
    },

    /**
     * Close modal
     */
    close() {
        this.modal.classList.remove('active');
        document.body.classList.remove('modal-open');
        
        // Dispose modal chart instance to free memory
        if (this.modalChartInstance) {
            this.modalChartInstance.dispose();
            this.modalChartInstance = null;
        }

        this.currentChartId = null;
        this.currentChartTitle = null;
    },

    /**
     * Get the original chart instance by ID
     * @param {string} chartId - ID of the chart element
     * @returns {Object|null} ECharts instance
     */
    getOriginalChartInstance(chartId) {
        const element = document.getElementById(chartId);
        if (!element) return null;

        // Get chart instance from echarts
        return echarts.getInstanceByDom(element);
    },

    /**
     * Update modal chart (called when data changes)
     */
    updateModalChart() {
        if (!this.modal.classList.contains('active') || !this.currentChartId) {
            return;
        }

        const originalChart = this.getOriginalChartInstance(this.currentChartId);
        if (originalChart && this.modalChartInstance) {
            const option = originalChart.getOption();
            this.modalChartInstance.setOption(option, true);
            this.modalChartInstance.resize();
        }
    }
};

// Initialize on DOM ready
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => ChartModal.init());
} else {
    ChartModal.init();
}

// Make available globally
window.ChartModal = ChartModal;
