let accelChart = null;
let gyroChart = null;
let currentEstado = "reposo";

function createLineChart(ctx, labels, datasets, title) {
  return new Chart(ctx, {
    type: 'line',
    data: {
      labels: labels,
      datasets: datasets
    },
    options: {
      responsive: true,
      elements: { point: { radius: 0 } },
      plugins: {
        title: { display: true, text: title },
        legend: { display: true }
      },
      scales: {
        x: { display: true, title: { display: true, text: 'Tiempo (s)' } },
        y: { display: true, title: { display: true, text: 'Magnitud' } }
      }
    }
  });
}

function buildDatasets(payload, type) {
  // type: 'accel' or 'gyro'
  const colors = {
    x: 'rgba(255,99,132,0.8)',
    y: 'rgba(54,162,235,0.8)',
    z: 'rgba(75,192,192,0.8)'
  };
  return ['x','y','z'].map(axis => ({
    label: axis.toUpperCase(),
    data: payload[type][axis],
    borderColor: colors[axis],
    tension: 0.2,
    borderWidth: 1,
    pointRadius: 0
  }));
}

async function loadDataAndPlot(estado) {
  try {
    const res = await fetch(`/data?estado=${estado}`);
    const json = await res.json();
    const payload = json.payload;
    const labels = payload.t;

    // prepare datasets
    const accelDatasets = buildDatasets(payload, 'accel');
    const gyroDatasets = buildDatasets(payload, 'gyro');

    // destroy existing charts if any
    if (accelChart) accelChart.destroy();
    if (gyroChart) gyroChart.destroy();

    // create new
    const accelCtx = document.getElementById('accelChart').getContext('2d');
    accelChart = createLineChart(accelCtx, labels, accelDatasets, `Acelerómetro — ${estado}`);

    const gyroCtx = document.getElementById('gyroChart').getContext('2d');
    gyroChart = createLineChart(gyroCtx, labels, gyroDatasets, `Giroscopio — ${estado}`);
  } catch (err) {
    console.error('Error cargando datos:', err);
  }
}

document.addEventListener('DOMContentLoaded', () => {
  // inicializar con reposo
  loadDataAndPlot(currentEstado);

  // dropdown handlers
  document.querySelectorAll('.estado-option').forEach(el => {
    el.addEventListener('click', (ev) => {
      ev.preventDefault();
      const estado = el.getAttribute('data-estado');
      currentEstado = estado;
      document.getElementById('estadoLabel').textContent = estado.charAt(0).toUpperCase() + estado.slice(1);
      loadDataAndPlot(estado);
    });
  });
});
