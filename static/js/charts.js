/** Chart.js visualizations for statistics page */

(function () {
  if (!window.CHART_DATA || !window.Chart) return;

  const data = window.CHART_DATA;
  const colors = window.CHART_COLORS || [];

  const css = getComputedStyle(document.documentElement);
  const textColor = css.getPropertyValue('--text-muted').trim() || '#5A6B5A';
  const gridColor = css.getPropertyValue('--border').trim() || '#C8D9C8';
  const primary = css.getPropertyValue('--primary').trim() || '#1B5E20';
  const accent = css.getPropertyValue('--accent').trim() || '#C9A227';

  const baseOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        labels: { color: textColor, font: { family: 'Inter' } },
      },
    },
  };

  const pieCtx = document.getElementById('pieChart');
  if (pieCtx && data.pie.labels.length) {
    new Chart(pieCtx, {
      type: 'pie',
      data: {
        labels: data.pie.labels,
        datasets: [{
          data: data.pie.data,
          backgroundColor: colors.slice(0, data.pie.labels.length),
          borderWidth: 2,
          borderColor: css.getPropertyValue('--surface').trim() || '#fff',
        }],
      },
      options: {
        ...baseOptions,
        plugins: {
          ...baseOptions.plugins,
          legend: { position: 'right', labels: { color: textColor } },
        },
      },
    });
  }

  const barCtx = document.getElementById('barChart');
  if (barCtx && data.bar.labels.length) {
    new Chart(barCtx, {
      type: 'bar',
      data: {
        labels: data.bar.labels,
        datasets: [{
          label: 'Avg Distance (yds)',
          data: data.bar.data,
          backgroundColor: primary,
          borderRadius: 6,
        }],
      },
      options: {
        ...baseOptions,
        plugins: { ...baseOptions.plugins, legend: { display: false } },
        scales: {
          x: { ticks: { color: textColor }, grid: { display: false } },
          y: {
            ticks: { color: textColor },
            grid: { color: gridColor },
            beginAtZero: true,
          },
        },
      },
    });
  }

  const lineCtx = document.getElementById('lineChart');
  if (lineCtx && data.line.labels.length) {
    new Chart(lineCtx, {
      type: 'line',
      data: {
        labels: data.line.labels,
        datasets: [{
          label: 'Avg Distance (yds)',
          data: data.line.data,
          borderColor: accent,
          backgroundColor: accent + '33',
          fill: true,
          tension: 0.3,
          pointBackgroundColor: accent,
          pointRadius: 4,
        }],
      },
      options: {
        ...baseOptions,
        scales: {
          x: { ticks: { color: textColor }, grid: { color: gridColor } },
          y: {
            ticks: { color: textColor },
            grid: { color: gridColor },
            beginAtZero: false,
          },
        },
      },
    });
  }
})();
