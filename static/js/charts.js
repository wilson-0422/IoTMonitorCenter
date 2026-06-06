var chartInstances = {};

function createLineChart(canvasId, labels, datasets, options) {
    var canvas = document.getElementById(canvasId);
    if (!canvas) return null;
    var ctx = canvas.getContext('2d');
    if (chartInstances[canvasId]) {
        chartInstances[canvasId].destroy();
    }
    var chart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: datasets,
        },
        options: Object.assign({
            responsive: true,
            interaction: {
                intersect: false,
                mode: 'index',
            },
            plugins: {
                legend: { position: 'top' },
                tooltip: {
                    callbacks: {
                        label: function(ctx) {
                            return ctx.dataset.label + ': ' + ctx.parsed.y.toFixed(2);
                        }
                    }
                }
            },
            scales: {
                x: {
                    display: true,
                    title: { display: true, text: '时间' },
                    ticks: { maxTicksLimit: 12 },
                },
                y: {
                    display: true,
                    title: { display: true, text: '' },
                    beginAtZero: false,
                }
            }
        }, options),
    });
    chartInstances[canvasId] = chart;
    return chart;
}

function destroyChart(canvasId) {
    if (chartInstances[canvasId]) {
        chartInstances[canvasId].destroy();
        delete chartInstances[canvasId];
    }
}

function destroyAllCharts() {
    for (var key in chartInstances) {
        chartInstances[key].destroy();
    }
    chartInstances = {};
}

function formatTime(isoString) {
    if (!isoString) return '';
    var d = new Date(isoString);
    return d.toLocaleString('zh-CN', { hour: '2-digit', minute: '2-digit', second: '2-digit' });
}