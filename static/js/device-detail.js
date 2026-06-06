async function initDetailChart(deviceId, metrics) {
    if (!metrics || metrics.length === 0) return;

    var metricSelect = document.getElementById('chartMetric');
    var intervalSelect = document.getElementById('chartInterval');
    var hoursSelect = document.getElementById('chartHours');

    async function loadChart() {
        var metric = metricSelect.value;
        var interval = intervalSelect.value;
        var hours = hoursSelect.value;
        try {
            var resp = await fetch('/devices/api/' + deviceId + '/aggregated?metric_name=' + metric + '&interval=' + interval + '&hours=' + hours);
            var data = await resp.json();
            var labels = data.data.map(function(d) { return d.time; });
            var avgValues = data.data.map(function(d) { return d.avg; });
            var minValues = data.data.map(function(d) { return d.min; });
            var maxValues = data.data.map(function(d) { return d.max; });

            createLineChart('dataChart', labels, [
                {
                    label: metric + ' (平均值)',
                    data: avgValues,
                    borderColor: 'rgb(54, 162, 235)',
                    backgroundColor: 'rgba(54, 162, 235, 0.1)',
                    fill: true,
                    tension: 0.4,
                    borderWidth: 2,
                },
                {
                    label: metric + ' (最小值)',
                    data: minValues,
                    borderColor: 'rgb(40, 167, 69)',
                    borderDash: [5, 5],
                    tension: 0.4,
                    borderWidth: 1,
                    fill: false,
                },
                {
                    label: metric + ' (最大值)',
                    data: maxValues,
                    borderColor: 'rgb(220, 53, 69)',
                    borderDash: [5, 5],
                    tension: 0.4,
                    borderWidth: 1,
                    fill: false,
                },
            ]);
        } catch (err) {
            console.error('Failed to load chart data:', err);
        }
    }

    metricSelect.addEventListener('change', loadChart);
    intervalSelect.addEventListener('change', loadChart);
    hoursSelect.addEventListener('change', loadChart);

    loadChart();
}