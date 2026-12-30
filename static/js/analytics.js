/* HospitalCare Analytics Charts - requires local vendor/chart.umd.min.js loaded before this file */
(function () {
  'use strict';

  function readJson(id) {
    var el = document.getElementById(id);
    if (!el) return null;
    try {
      return JSON.parse(el.textContent);
    } catch (err) {
      return null;
    }
  }

  function init() {
    if (typeof window.Chart === 'undefined') return;
    var Chart = window.Chart;

    var palette = {
      accent: '#00D5E8',
      success: '#22C993',
      warning: '#FFB84D',
      danger: '#FF647C',
      muted: '#94A9BC',
      surface: '#102F49',
      deep: '#06182B'
    };

    Chart.defaults.font.family = "'Inter', system-ui, -apple-system, sans-serif";
    Chart.defaults.font.size = 12;
    Chart.defaults.color = palette.muted;

    var tooltip = {
      backgroundColor: 'rgba(6, 24, 43, 0.96)',
      titleColor: '#FFFFFF',
      bodyColor: '#FFFFFF',
      borderColor: 'rgba(0, 213, 232, 0.32)',
      borderWidth: 1,
      padding: 12,
      cornerRadius: 8,
      boxPadding: 5,
      usePointStyle: true
    };

    var legendBottom = {
      display: true,
      position: 'bottom',
      labels: {
        color: palette.muted,
        usePointStyle: true,
        pointStyle: 'circle',
        boxWidth: 8,
        boxHeight: 8,
        padding: 16
      }
    };

    var linearScales = {
      x: {
        grid: { display: false },
        border: { display: false },
        ticks: { color: palette.muted, maxRotation: 35, autoSkip: true }
      },
      y: {
        beginAtZero: true,
        grid: { color: 'rgba(148, 169, 188, 0.10)' },
        border: { display: false },
        ticks: { color: palette.muted, precision: 0 }
      }
    };

    /* 1. Monthly appointment trend (line or bar) */
    var monthlyCanvas = document.getElementById('chart-monthly');
    var monthlyLabels = readJson('data-monthly-labels');
    var monthlyData = readJson('data-monthly-data');
    if (monthlyCanvas && monthlyLabels && monthlyData) {
      var monthlyType = monthlyCanvas.getAttribute('data-chart-type') || 'line';
      var monthlyDataset = {
        label: 'Appointments',
        data: monthlyData,
        borderColor: palette.accent,
        backgroundColor: monthlyType === 'bar' ? 'rgba(0, 213, 232, 0.78)' : 'rgba(0, 213, 232, 0.12)',
        hoverBackgroundColor: palette.accent,
        borderWidth: monthlyType === 'bar' ? 0 : 2.5,
        borderRadius: monthlyType === 'bar' ? 8 : 0,
        maxBarThickness: 38,
        fill: monthlyType !== 'bar',
        tension: 0.38,
        pointBackgroundColor: palette.deep,
        pointBorderColor: palette.accent,
        pointBorderWidth: 2,
        pointRadius: 4,
        pointHoverRadius: 6
      };

      if (monthlyType !== 'bar') {
        try {
          var ctx = monthlyCanvas.getContext('2d');
          var gradient = ctx.createLinearGradient(0, 0, 0, 300);
          gradient.addColorStop(0, 'rgba(0, 213, 232, 0.30)');
          gradient.addColorStop(1, 'rgba(0, 213, 232, 0.0)');
          monthlyDataset.backgroundColor = gradient;
        } catch (err) { /* fallback solid rgba fill already set */ }
      }

      new Chart(monthlyCanvas, {
        type: monthlyType,
        data: {
          labels: monthlyLabels,
          datasets: [monthlyDataset]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          interaction: { mode: 'index', intersect: false },
          plugins: {
            legend: { display: false },
            tooltip: tooltip
          },
          scales: linearScales
        }
      });
    }

    /* 2. Appointment status doughnut */
    var statusCanvas = document.getElementById('chart-status');
    var statusLabels = readJson('data-status-labels');
    var statusData = readJson('data-status-data');
    if (statusCanvas && statusLabels && statusData) {
      new Chart(statusCanvas, {
        type: 'doughnut',
        data: {
          labels: statusLabels,
          datasets: [{
            data: statusData,
            backgroundColor: [palette.warning, palette.accent, palette.success, palette.danger],
            borderColor: palette.surface,
            borderWidth: 3,
            hoverOffset: 6
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          cutout: '68%',
          plugins: {
            legend: legendBottom,
            tooltip: tooltip
          }
        }
      });
    }

    /* 3. Department comparison bar chart */
    var deptCanvas = document.getElementById('chart-departments');
    var deptLabels = readJson('data-dept-labels');
    var deptAppt = readJson('data-dept-appt');
    var deptDoctors = readJson('data-dept-doctors');
    if (deptCanvas && deptLabels && deptAppt) {
      var deptDatasets = [{
        label: 'Appointments',
        data: deptAppt,
        backgroundColor: 'rgba(0, 213, 232, 0.78)',
        hoverBackgroundColor: palette.accent,
        borderRadius: 6,
        maxBarThickness: 32
      }];
      if (deptDoctors) {
        deptDatasets.push({
          label: 'Doctors',
          data: deptDoctors,
          backgroundColor: 'rgba(34, 201, 147, 0.78)',
          hoverBackgroundColor: palette.success,
          borderRadius: 6,
          maxBarThickness: 32
        });
      }

      new Chart(deptCanvas, {
        type: 'bar',
        data: {
          labels: deptLabels,
          datasets: deptDatasets
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: deptDoctors ? legendBottom : { display: false },
            tooltip: tooltip
          },
          scales: linearScales
        }
      });
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
