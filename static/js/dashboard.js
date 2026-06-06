function initDashboardCharts(deviceStats, alertStats) {
    var ctx1 = document.getElementById('deviceStatusChart').getContext('2d');
    new Chart(ctx1, {
        type: 'doughnut',
        data: {
            labels: ['在线', '离线', '维护中', '故障'],
            datasets: [{
                data: [deviceStats.online, deviceStats.offline, deviceStats.maintenance, deviceStats.error],
                backgroundColor: ['#28a745', '#6c757d', '#ffc107', '#dc3545'],
                borderWidth: 2,
                borderColor: '#fff',
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: { position: 'bottom' },
            },
        }
    });

    var ctx2 = document.getElementById('deviceTypeChart').getContext('2d');
    var typeLabels = deviceStats.device_types.map(function(t) { return t.type; });
    var typeData = deviceStats.device_types.map(function(t) { return t.count; });
    var colors = ['#4e73df', '#1cc88a', '#36b9cc', '#f6c23e', '#e74a3b', '#858796', '#5a5c69', '#2e59d9', '#17a673', '#2c9faf'];
    new Chart(ctx2, {
        type: 'bar',
        data: {
            labels: typeLabels,
            datasets: [{
                label: '数量',
                data: typeData,
                backgroundColor: colors.slice(0, typeLabels.length),
                borderWidth: 0,
                borderRadius: 6,
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: { display: false },
            },
            scales: {
                y: { beginAtZero: true, ticks: { stepSize: 1 } },
            },
        }
    });

    var ctx3 = document.getElementById('alertStatsChart').getContext('2d');
    new Chart(ctx3, {
        type: 'bar',
        data: {
            labels: ['已触发', '已确认', '已解决'],
            datasets: [{
                label: '数量',
                data: [alertStats.triggered, alertStats.acknowledged, alertStats.resolved],
                backgroundColor: ['#dc3545', '#ffc107', '#28a745'],
                borderWidth: 0,
                borderRadius: 6,
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: { display: false },
            },
            scales: {
                y: { beginAtZero: true, ticks: { stepSize: 1 } },
            },
        }
    });
}