/**
 * Code Delta Chart - Time series of lines added/removed/changed/reworked
 */

const CodeDeltaChart = {
    chart: null,
    element: null,
    currentData: null,

    /**
     * Get theme color from CSS variable
     * @param {string} varName
     * @returns {string}
     */
    getThemeColor(varName) {
        return getComputedStyle(document.documentElement)
            .getPropertyValue(varName).trim();
    },

    /**
     * Initialize the chart
     * @param {string} elementId - DOM element ID
     */
    init(elementId) {
        this.element = document.getElementById(elementId);
        if (!this.element) {
            console.warn(`Element ${elementId} not found`);
            return;
        }
        this.chart = echarts.init(this.element);

        // Handle resize
        window.addEventListener('resize', () => {
            this.chart?.resize();
        });

        // Handle theme changes
        window.addEventListener('theme-changed', () => {
            if (this.currentData) {
                this.update(this.currentData);
            }
        });
    },

    /**
     * Update chart with data
     * @param {Array} data - Time series data [{date, lines_added, lines_removed, lines_changed, lines_reworked, net}]
     */
    update(data) {
        if (!this.chart) return;

        this.currentData = data;
        const successColor = this.getThemeColor('--color-success');
        const dangerColor = this.getThemeColor('--color-danger');
        const infoColor = this.getThemeColor('--color-info') || '#3b82f6';  // Blue fallback
        const warningColor = this.getThemeColor('--color-warning') || '#f59e0b';  // Orange fallback
        const textColor = this.getThemeColor('--color-text');
        const textMutedColor = this.getThemeColor('--color-text-muted');
        const borderColor = this.getThemeColor('--color-border');

        const option = {
            tooltip: {
                trigger: 'axis',
                axisPointer: {
                    type: 'shadow'
                },
                backgroundColor: this.getThemeColor('--color-surface'),
                borderColor: borderColor,
                textStyle: {
                    color: textColor
                },
                formatter: (params) => {
                    const added = params[0];
                    const removed = params[1];
                    const changed = params[2];
                    const reworked = params[3];
                    const dataPoint = data[added.dataIndex];
                    const net = dataPoint?.net || 0;
                    const linesChanged = dataPoint?.lines_changed || 0;
                    const linesReworked = dataPoint?.lines_reworked || 0;
                    return `${added.name}<br/>
                            <span style="color:${successColor}">Added: +${added.value.toLocaleString()}</span><br/>
                            <span style="color:${dangerColor}">Removed: -${Math.abs(removed.value).toLocaleString()}</span><br/>
                            <span style="color:${infoColor}">Changed: ~${linesChanged.toLocaleString()}</span><br/>
                            <span style="color:${warningColor}">Reworked: ↻${linesReworked.toLocaleString()}</span><br/>
                            Net: ${net >= 0 ? '+' : ''}${net.toLocaleString()}`;
                }
            },
            legend: {
                data: ['Added', 'Removed', 'Changed', 'Reworked'],
                bottom: 0,
                textStyle: {
                    color: textMutedColor
                }
            },
            grid: {
                left: '3%',
                right: '4%',
                bottom: '15%',
                containLabel: true
            },
            xAxis: {
                type: 'category',
                data: data.map(d => d.date),
                axisLabel: {
                    rotate: 45,
                    fontSize: 10,
                    color: textMutedColor
                },
                axisLine: {
                    lineStyle: { color: borderColor }
                }
            },
            yAxis: {
                type: 'value',
                axisLabel: {
                    formatter: (v) => v >= 0 ? `+${v.toLocaleString()}` : v.toLocaleString(),
                    color: textMutedColor
                },
                axisLine: {
                    lineStyle: { color: borderColor }
                },
                splitLine: {
                    lineStyle: { color: borderColor, opacity: 0.5 }
                }
            },
            series: [
                {
                    name: 'Added',
                    type: 'bar',
                    stack: 'positive',
                    data: data.map(d => d.lines_added),
                    itemStyle: {
                        color: successColor
                    }
                },
                {
                    name: 'Removed',
                    type: 'bar',
                    stack: 'negative',
                    data: data.map(d => -d.lines_removed),
                    itemStyle: {
                        color: dangerColor
                    }
                },
                {
                    name: 'Changed',
                    type: 'bar',
                    stack: 'positive',
                    data: data.map(d => d.lines_changed || 0),
                    itemStyle: {
                        color: infoColor
                    }
                },
                {
                    name: 'Reworked',
                    type: 'bar',
                    stack: 'positive',
                    data: data.map(d => d.lines_reworked || 0),
                    itemStyle: {
                        color: warningColor
                    }
                }
            ]
        };

        this.chart.setOption(option, true);
        
        // Update modal if open
        if (window.ChartModal) {
            window.ChartModal.updateModalChart();
        }
    },

    /**
     * Show empty state
     */
    showEmpty() {
        if (!this.chart) return;

        const textMutedColor = this.getThemeColor('--color-text-muted');
        this.chart.setOption({
            title: {
                text: 'No data available',
                left: 'center',
                top: 'center',
                textStyle: {
                    color: textMutedColor,
                    fontSize: 14
                }
            },
            xAxis: { show: false },
            yAxis: { show: false },
            series: []
        }, true);
    }
};

// Make available globally
window.CodeDeltaChart = CodeDeltaChart;
