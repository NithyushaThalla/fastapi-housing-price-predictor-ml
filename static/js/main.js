const results = window.results;
if(results) {
    const bestPrice = Math.max(...Object.values(results));

    // Highlight best widget
    const widgets = document.querySelectorAll('.widget-card');
    widgets.forEach(widget => {
        if (parseFloat(widget.dataset.price) === bestPrice) {
            widget.classList.add('border-success');
            widget.querySelector('.card-header').classList.replace('bg-primary','bg-success');
        }
    });

    // Chart.js bar chart
    const ctx = document.getElementById('predictionChart').getContext('2d');
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: Object.keys(results),
            datasets: [{
                label: 'Price (Lakh)',
                data: Object.values(results),
                backgroundColor: Object.values(results).map(p => p===bestPrice?'rgba(40,167,69,0.7)':'rgba(54,162,235,0.7)'),
                borderColor: Object.values(results).map(p => p===bestPrice?'rgba(40,167,69,1)':'rgba(54,162,235,1)'),
                borderWidth: 1
            }]
        },
        options: { responsive:true, plugins:{legend:{display:false}} }
    });
}
