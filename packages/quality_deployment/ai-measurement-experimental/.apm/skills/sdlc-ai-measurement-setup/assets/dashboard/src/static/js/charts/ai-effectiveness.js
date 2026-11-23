/**
 * AI Effectiveness Chart - Time series of AI effectiveness
 */

const AIEffectivenessChart = {
    chart: null,
    element: null,
    currentData: null,
    currentGroupedData: null,
    currentGroupBy: null,

    // Color palette for grouped lines
    GROUP_COLORS: [
        '#ef4444', // Red - Very low / Trivial
        '#f97316', // Orange - Low / Easy
        '#eab308', // Yellow - Moderate
        '#22c55e', // Green - High / Complex
        '#3b82f6'  // Blue - Very high / Very complex
    ],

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
            if (this.currentGroupedData && this.currentGroupBy) {
                this.updateGrouped(this.currentGroupedData, this.currentGroupBy);
            } else if (this.currentData) {
                this.update(this.currentData);
            }
        });
    },

    /**
     * Update chart with single-line data
     * @param {Array} data - Time series data [{date, value, count}]
     */
    update(data) {
        if (!this.chart) return;

        this.currentData = data;
        this.currentGroupedData = null;
        this.currentGroupBy = null;

        const primaryColor = this.getThemeColor('--color-chart-primary');
        const textColor = this.getThemeColor('--color-text');
        const textMutedColor = this.getThemeColor('--color-text-muted');
        const borderColor = this.getThemeColor('--color-border');

        const option = {
            tooltip: {
                trigger: 'axis',
                backgroundColor: this.getThemeColor('--color-surface'),
                borderColor: borderColor,
                textStyle: {
                    color: textColor
                },
                formatter: (params) => {
                    const p = params[0];
                    return `${p.name}<br/>
                            AI Effectiveness: ${(p.value * 100).toFixed(1)}%<br/>
                            Commits: ${data[p.dataIndex]?.count || 0}`;
                }
            },
            legend: {
                show: false
            },
            grid: {
                left: '3%',
                right: '4%',
                bottom: '3%',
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
                min: 0,
                max: 1,
                axisLabel: {
                    formatter: (v) => `${(v * 100).toFixed(0)}%`,
                    color: textMutedColor
                },
                axisLine: {
                    lineStyle: { color: borderColor }
                },
                splitLine: {
                    lineStyle: { color: borderColor, opacity: 0.5 }
                }
            },
            series: [{
                name: 'AI Effectiveness',
                type: 'line',
                data: data.map(d => d.value),
                smooth: true,
                areaStyle: {
                    color: primaryColor,
                    opacity: 0.2
                },
                lineStyle: {
                    width: 2,
                    color: primaryColor
                },
                itemStyle: {
                    color: primaryColor
                }
            }]
        };

        this.chart.setOption(option, true);

        // Update modal if open
        if (window.ChartModal) {
            window.ChartModal.updateModalChart();
        }
    },

    /**
     * Update chart with grouped data (5 lines)
     * @param {Object} data - Grouped data { "1": [{date, value, count}], "2": [...], ... }
     * @param {string} groupBy - 'business_value' or 'complexity'
     */
    updateGrouped(data, groupBy) {
        if (!this.chart) return;

        this.currentData = null;
        this.currentGroupedData = data;
        this.currentGroupBy = groupBy;

        const textColor = this.getThemeColor('--color-text');
        const textMutedColor = this.getThemeColor('--color-text-muted');
        const borderColor = this.getThemeColor('--color-border');

        // Get labels based on groupBy
        const labels = groupBy === 'business_value' 
            ? BUSINESS_VALUE_LABELS 
            : PROBLEM_COMPLEXITY_LABELS;

        // Collect all unique dates across all groups
        const allDates = new Set();
        for (let i = 1; i <= 5; i++) {
            const groupData = data[String(i)] || [];
            groupData.forEach(d => allDates.add(d.date));
        }
        const sortedDates = Array.from(allDates).sort();

        // Build series for each group
        const series = [];
        for (let i = 1; i <= 5; i++) {
            const groupData = data[String(i)] || [];
            const dateValueMap = {};
            groupData.forEach(d => {
                dateValueMap[d.date] = d.value;
            });

            series.push({
                name: labels[i] || String(i),
                type: 'line',
                data: sortedDates.map(date => dateValueMap[date] !== undefined ? dateValueMap[date] : null),
                smooth: true,
                connectNulls: true,
                lineStyle: {
                    width: 2,
                    color: this.GROUP_COLORS[i - 1]
                },
                itemStyle: {
                    color: this.GROUP_COLORS[i - 1]
                },
                symbol: 'circle',
                symbolSize: 6
            });
        }

        const option = {
            tooltip: {
                trigger: 'axis',
                backgroundColor: this.getThemeColor('--color-surface'),
                borderColor: borderColor,
                textStyle: {
                    color: textColor
                },
                formatter: (params) => {
                    let result = params[0]?.axisValue || '';
                    params.forEach(p => {
                        if (p.value !== null && p.value !== undefined) {
                            result += `<br/><span style="display:inline-block;width:10px;height:10px;background:${p.color};border-radius:50%;margin-right:5px;"></span>${p.seriesName}: ${(p.value * 100).toFixed(1)}%`;
                        }
                    });
                    return result;
                }
            },
            legend: {
                show: true,
                bottom: 0,
                textStyle: {
                    color: textMutedColor,
                    fontSize: 11
                },
                itemWidth: 16,
                itemHeight: 10
            },
            grid: {
                left: '3%',
                right: '4%',
                bottom: '15%',
                containLabel: true
            },
            xAxis: {
                type: 'category',
                data: sortedDates,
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
                min: 0,
                max: 1,
                axisLabel: {
                    formatter: (v) => `${(v * 100).toFixed(0)}%`,
                    color: textMutedColor
                },
                axisLine: {
                    lineStyle: { color: borderColor }
                },
                splitLine: {
                    lineStyle: { color: borderColor, opacity: 0.5 }
                }
            },
            series: series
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

        this.currentData = null;
        this.currentGroupedData = null;
        this.currentGroupBy = null;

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
            legend: { show: false },
            xAxis: { show: false },
            yAxis: { show: false },
            series: []
        }, true);
    }
};

// Make available globally
window.AIEffectivenessChart = AIEffectivenessChart;
