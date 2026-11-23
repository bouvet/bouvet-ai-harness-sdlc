/**
 * Usage Ranking Charts - Bar charts for model and tool usage
 */

/**
 * Get theme color from CSS variable
 * @param {string} varName
 * @returns {string}
 */
function getThemeColor(varName) {
    return getComputedStyle(document.documentElement)
        .getPropertyValue(varName).trim();
}

const UsageRankingChart = {
    /**
     * Create a usage ranking chart
     * @param {string} elementId - DOM element ID
     * @param {string} title - Chart title
     * @returns {Object} Chart controller
     */
    create(elementId, title) {
        const element = document.getElementById(elementId);
        if (!element) {
            console.warn(`Element ${elementId} not found`);
            return null;
        }

        const chart = echarts.init(element);
        let currentData = null;
        let currentLabelKey = 'model';

        // Handle resize
        window.addEventListener('resize', () => {
            chart?.resize();
        });

        const controller = {
            chart,
            element,

            /**
             * Update chart with data
             * @param {Array} data - Usage data [{model/tool, commit_count, percentage}]
             * @param {string} labelKey - Key for the label (e.g., 'model' or 'tool')
             */
            update(data, labelKey = 'model') {
                if (!chart || !data.length) {
                    this.showEmpty();
                    return;
                }

                currentData = data;
                currentLabelKey = labelKey;

                const primaryColor = getThemeColor('--color-chart-primary');
                const textColor = getThemeColor('--color-text');
                const textMutedColor = getThemeColor('--color-text-muted');
                const borderColor = getThemeColor('--color-border');
                const surfaceColor = getThemeColor('--color-surface');

                // Reverse for bottom-to-top display
                const sortedData = [...data].reverse();

                const option = {
                    tooltip: {
                        trigger: 'axis',
                        axisPointer: {
                            type: 'shadow'
                        },
                        backgroundColor: surfaceColor,
                        borderColor: borderColor,
                        textStyle: {
                            color: textColor
                        },
                        formatter: (params) => {
                            const p = params[0];
                            const item = sortedData[p.dataIndex];
                            return `${item[labelKey]}<br/>
                                    Commits: ${item.commit_count}<br/>
                                    Share: ${item.percentage.toFixed(1)}%`;
                        }
                    },
                    grid: {
                        left: '3%',
                        right: '15%',
                        bottom: '3%',
                        containLabel: true
                    },
                    xAxis: {
                        type: 'value',
                        axisLabel: {
                            formatter: (v) => v.toLocaleString(),
                            color: textMutedColor
                        },
                        axisLine: {
                            lineStyle: { color: borderColor }
                        },
                        splitLine: {
                            lineStyle: { color: borderColor, opacity: 0.5 }
                        }
                    },
                    yAxis: {
                        type: 'category',
                        data: sortedData.map(d => d[labelKey]),
                        axisLabel: {
                            width: 180,
                            overflow: 'break',
                            fontSize: 11,
                            color: textMutedColor
                        },
                        axisLine: {
                            lineStyle: { color: borderColor }
                        }
                    },
                    series: [{
                        name: 'Commits',
                        type: 'bar',
                        data: sortedData.map(d => d.commit_count),
                        itemStyle: {
                            color: primaryColor
                        },
                        label: {
                            show: true,
                            position: 'right',
                            formatter: (params) => {
                                const item = sortedData[params.dataIndex];
                                return `${item.percentage.toFixed(1)}%`;
                            },
                            fontSize: 10,
                            color: textMutedColor
                        }
                    }]
                };

                chart.setOption(option, true);
                
                // Update modal if open
                if (window.ChartModal) {
                    window.ChartModal.updateModalChart();
                }
            },

            /**
             * Show empty state
             */
            showEmpty() {
                const textMutedColor = getThemeColor('--color-text-muted');
                chart.setOption({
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
            },

            /**
             * Re-render with current data (for theme changes)
             */
            refresh() {
                if (currentData) {
                    this.update(currentData, currentLabelKey);
                }
            }
        };

        // Handle theme changes
        window.addEventListener('theme-changed', () => {
            controller.refresh();
        });

        return controller;
    }
};

// Make available globally
window.UsageRankingChart = UsageRankingChart;
