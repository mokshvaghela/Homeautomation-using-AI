/**
 * ============================================================
 * script.js — Home Automation AI Frontend Logic
 * ============================================================
 * Handles:
 *  - Section navigation
 *  - API calls to Flask backend
 *  - Device toggle controls
 *  - Sensor display & gauge animation
 *  - AI trigger & recommendations
 *  - Energy stats
 *  - Activity logs
 *  - Auto-refresh every 15 seconds
 * ============================================================
 */

// ---- State ----
let allDevices = [];
let currentFilter = 'all';

// ---- Device icons by type ----
const DEVICE_ICONS = {
  light:     '💡',
  fan:       '🌀',
  ac:        '❄️',
  door_lock: '🔒',
  camera:    '📷',
  appliance: '📺',
};

const DEVICE_ICON_CLASS = {
  light:     'di-light',
  fan:       'di-fan',
  ac:        'di-ac',
  door_lock: 'di-lock',
  camera:    'di-camera',
  appliance: 'di-appliance',
};

// ============================================================
// NAVIGATION
// ============================================================
function showSection(name, el) {
  // Hide all sections
  document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
  // Deactivate all nav items
  document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));

  // Activate target
  document.getElementById('section-' + name).classList.add('active');
  if (el) el.classList.add('active');

  // Update topbar title
  const titles = {
    dashboard: 'Dashboard',
    devices:   'All Devices',
    sensors:   'Sensor Data',
    ai:        'AI Engine',
    energy:    'Energy Monitor',
    logs:      'Activity Log',
  };
  document.getElementById('page-title').textContent = titles[name] || name;

  // Close sidebar on mobile after navigation
  document.getElementById('sidebar').classList.remove('open');

  // Fetch data for the selected section
  if (name === 'dashboard') { fetchDashboard(); }
  if (name === 'devices')   { fetchDevices(); }
  if (name === 'sensors')   { fetchSensors(); }
  if (name === 'ai')        { fetchRecommendations(); }
  if (name === 'energy')    { fetchEnergy(); }
  if (name === 'logs')      { fetchLogs(); }
}

function toggleSidebar() {
  document.getElementById('sidebar').classList.toggle('open');
}

// ============================================================
// CLOCK
// ============================================================
function updateClock() {
  const now = new Date();
  const h = String(now.getHours()).padStart(2, '0');
  const m = String(now.getMinutes()).padStart(2, '0');
  const s = String(now.getSeconds()).padStart(2, '0');
  const el = document.getElementById('clock');
  if (el) el.textContent = `${h}:${m}:${s}`;
}
setInterval(updateClock, 1000);
updateClock();

// ============================================================
// TOAST NOTIFICATION
// ============================================================
function showToast(msg, type = 'info') {
  const toast = document.getElementById('toast');
  toast.textContent = msg;
  toast.className = `toast show ${type}`;
  setTimeout(() => { toast.classList.remove('show'); }, 3000);
}

// ============================================================
// API HELPER
// ============================================================
async function apiGet(endpoint) {
  try {
    const res = await fetch(endpoint);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    return await res.json();
  } catch (err) {
    console.error('API GET error:', endpoint, err);
    showToast('Network error: ' + err.message, 'error');
    return null;
  }
}

async function apiPost(endpoint, body = {}) {
  try {
    const res = await fetch(endpoint, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    return await res.json();
  } catch (err) {
    console.error('API POST error:', endpoint, err);
    showToast('Network error: ' + err.message, 'error');
    return null;
  }
}

// ============================================================
// DASHBOARD
// ============================================================
async function fetchDashboard() {
  const [devices, sensors, energy] = await Promise.all([
    apiGet('/api/devices'),
    apiGet('/api/sensors'),
    apiGet('/api/energy'),
  ]);

  if (devices) {
    allDevices = devices;
    renderQuickDeviceGrid(devices);

    // Update stat cards
    const lightsOn = devices.filter(d => d.type === 'light' && d.state === 1).length;
    document.getElementById('stat-lights').textContent = lightsOn;
    document.getElementById('stat-active').textContent =
      devices.filter(d => d.state === 1).length + ' / ' + devices.length;
  }

  if (sensors) {
    renderSensorMiniGrid(sensors);
    const tempSensor = sensors.find(s => s.name === 'temperature');
    if (tempSensor) {
      document.getElementById('stat-temp').textContent = tempSensor.value + '°C';
    }
  }

  if (energy) {
    document.getElementById('stat-watts').textContent = energy.estimated_watts + ' W';
  }
}

// ============================================================
// DEVICES
// ============================================================
async function fetchDevices() {
  const devices = await apiGet('/api/devices');
  if (!devices) return;
  allDevices = devices;
  renderDeviceFullGrid(devices, currentFilter);
}

function filterDevices(type, btn) {
  currentFilter = type;
  document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  renderDeviceFullGrid(allDevices, type);
}

function renderDeviceFullGrid(devices, filter = 'all') {
  const grid = document.getElementById('device-full-grid');
  const filtered = filter === 'all' ? devices : devices.filter(d => d.type === filter);

  if (!filtered.length) {
    grid.innerHTML = '<div class="loading-msg">No devices found for this filter.</div>';
    return;
  }

  grid.innerHTML = filtered.map(d => `
    <div class="device-card ${d.state ? 'on' : ''}" id="dcard-${d.id}">
      <div class="device-card-header">
        <div class="device-icon-wrap ${DEVICE_ICON_CLASS[d.type] || 'di-appliance'}">
          ${DEVICE_ICONS[d.type] || '🔌'}
        </div>
        <div>
          <div class="device-card-name">${d.name}</div>
          <div class="device-card-room">${d.room}</div>
        </div>
      </div>
      <div class="device-card-footer">
        <span class="mode-badge mode-${d.mode}">${d.mode}</span>
        <span class="state-label ${d.state ? 'state-on' : 'state-off'}">
          ${d.state ? '● ON' : '○ OFF'}
        </span>
        <label class="toggle-switch" onclick="event.stopPropagation()">
          <input type="checkbox" ${d.state ? 'checked' : ''}
            onchange="toggleDevice(${d.id}, this.checked)" />
          <span class="toggle-slider"></span>
        </label>
      </div>
    </div>
  `).join('');
}

async function toggleDevice(deviceId, isChecked) {
  const newState = isChecked ? 1 : 0;
  const result = await apiPost('/api/device/toggle', {
    device_id: deviceId,
    state: newState,
  });

  if (result && result.success) {
    showToast(`Device ${newState ? 'turned ON' : 'turned OFF'}`, newState ? 'success' : 'info');
    // Update local state
    const dev = allDevices.find(d => d.id === deviceId);
    if (dev) dev.state = newState;

    // Update card appearance without full re-render
    const card = document.getElementById('dcard-' + deviceId);
    if (card) {
      card.classList.toggle('on', newState === 1);
      const stateEl = card.querySelector('.state-label');
      if (stateEl) {
        stateEl.className = `state-label ${newState ? 'state-on' : 'state-off'}`;
        stateEl.textContent = newState ? '● ON' : '○ OFF';
      }
    }

    // Refresh dashboard stats if visible
    const dashActive = document.getElementById('section-dashboard').classList.contains('active');
    if (dashActive) fetchDashboard();
  }
}

// Quick device grid on dashboard
function renderQuickDeviceGrid(devices) {
  const grid = document.getElementById('quick-device-grid');
  // Show first 8 devices
  const shown = devices.slice(0, 8);

  grid.innerHTML = shown.map(d => `
    <div class="device-quick-card ${d.state ? 'on' : ''}" id="dqc-${d.id}">
      <div class="dqc-icon">${DEVICE_ICONS[d.type] || '🔌'}</div>
      <div class="dqc-name">${d.name}</div>
      <div class="dqc-room">${d.room}</div>
      <label class="toggle-switch" onclick="event.stopPropagation()">
        <input type="checkbox" ${d.state ? 'checked' : ''}
          onchange="toggleDevice(${d.id}, this.checked)" />
        <span class="toggle-slider"></span>
      </label>
    </div>
  `).join('');
}

// ============================================================
// SENSORS
// ============================================================
async function fetchSensors() {
  const sensors = await apiGet('/api/sensors');
  if (!sensors) return;

  renderSensorCards(sensors);
  renderSensorMiniGrid(sensors);

  // Update temperature gauge
  const tempSensor = sensors.find(s => s.name === 'temperature');
  if (tempSensor) updateTempGauge(tempSensor.value);
}

function renderSensorCards(sensors) {
  const grid = document.getElementById('sensor-cards-grid');
  if (!grid) return;

  const iconMap = {
    temperature: { icon: '🌡️', color: '#f97316' },
    motion:      { icon: '🚶', color: '#a855f7' },
    humidity:    { icon: '💧', color: '#3b82f6' },
    light_level: { icon: '☀️', color: '#eab308' },
  };

  grid.innerHTML = sensors.map(s => {
    const meta = iconMap[s.name] || { icon: '📡', color: '#06b6d4' };
    const displayVal = s.name === 'motion'
      ? (s.value ? 'DETECTED' : 'NONE')
      : s.value;
    return `
      <div class="sensor-card">
        <div class="sc-icon">${meta.icon}</div>
        <div class="sc-value" style="color:${meta.color}">${displayVal}</div>
        <div class="sc-unit">${s.unit}</div>
        <div class="sc-name">${s.name.replace('_', ' ').toUpperCase()}</div>
        <div class="sc-updated">Updated: ${s.updated || '—'}</div>
      </div>
    `;
  }).join('');
}

function renderSensorMiniGrid(sensors) {
  const grid = document.getElementById('sensor-mini-grid');
  if (!grid) return;

  const iconMap = {
    temperature: { icon: 'thermostat', color: '#f97316' },
    motion:      { icon: 'directions_walk', color: '#a855f7' },
    humidity:    { icon: 'water_drop', color: '#3b82f6' },
    light_level: { icon: 'light_mode', color: '#eab308' },
  };

  grid.innerHTML = sensors.map(s => {
    const meta = iconMap[s.name] || { icon: 'sensors', color: '#06b6d4' };
    const displayVal = s.name === 'motion'
      ? (s.value ? 'Motion!' : 'Clear')
      : s.value + (s.unit || '');
    return `
      <div class="sensor-mini-card">
        <span class="material-icons-round sm-icon" style="color:${meta.color};background:${meta.color}20">${meta.icon}</span>
        <div>
          <div class="sm-value" style="color:${meta.color}">${displayVal}</div>
          <div class="sm-name">${s.name.replace('_', ' ')}</div>
        </div>
      </div>
    `;
  }).join('');
}

// Temperature semi-circle gauge
function updateTempGauge(temp) {
  const maxTemp = 50;
  const pct = Math.min(temp / maxTemp, 1);

  // SVG arc: total arc length ≈ 251 (semicircle r=80)
  const totalLen = 251;
  const filled = pct * totalLen;

  const arc = document.getElementById('temp-arc');
  const needle = document.getElementById('temp-needle');
  const valEl = document.getElementById('gauge-temp-value');

  if (arc) arc.style.strokeDasharray = `${filled} ${totalLen - filled}`;

  // Needle angle: -180° to 0° maps to 0–50°C
  if (needle) {
    const angleDeg = -180 + pct * 180;
    const cx = 100, cy = 100, r = 72;
    const rad = (angleDeg - 90) * (Math.PI / 180);
    const x2 = cx + r * Math.cos(rad);
    const y2 = cy + r * Math.sin(rad);
    needle.setAttribute('x2', x2.toFixed(1));
    needle.setAttribute('y2', y2.toFixed(1));
  }

  if (valEl) valEl.textContent = temp + '°C';

  // Color the arc based on temp
  if (arc) {
    if (temp >= 35)      arc.style.stroke = '#ef4444';
    else if (temp >= 30) arc.style.stroke = '#f97316';
    else if (temp >= 22) arc.style.stroke = '#3b82f6';
    else                 arc.style.stroke = '#06b6d4';
  }
}

// ============================================================
// AI ENGINE
// ============================================================
async function triggerAI() {
  const box = document.getElementById('ai-output');
  box.style.display = 'block';
  box.textContent = 'Running AI decision cycle…';

  const result = await apiPost('/api/ai/run');

  if (result) {
    if (result.actions && result.actions.length > 0) {
      box.textContent = result.actions.join('\n');
      showToast(`AI took ${result.actions.length} action(s)`, 'success');
    } else {
      box.textContent = '[AI] No actions needed this cycle. System is stable.';
      showToast('AI cycle complete — no changes needed', 'info');
    }
  } else {
    box.textContent = '[ERROR] Could not reach AI engine.';
  }
}

async function fetchRecommendations() {
  const data = await apiGet('/api/ai/recommendations');
  const list = document.getElementById('recommendations-list');
  if (!data || !list) return;

  list.innerHTML = data.recommendations.map(r => `
    <div class="recommendation-item">${r}</div>
  `).join('');
}

// ============================================================
// ENERGY
// ============================================================
async function fetchEnergy() {
  const data = await apiGet('/api/energy');
  if (!data) return;

  document.getElementById('energy-watts').textContent = data.estimated_watts + ' W';
  document.getElementById('energy-kwh').textContent   = data.estimated_kwh_per_hour + ' kWh';
  document.getElementById('energy-on').textContent    = data.devices_on + ' / ' + data.total_devices;

  const maxWatts = 1500; // AC is the max
  const breakdown = document.getElementById('energy-breakdown');
  if (!breakdown) return;

  breakdown.innerHTML = data.device_breakdown
    .sort((a, b) => b.watts - a.watts)
    .map(d => {
      const pct = Math.round((d.watts / maxWatts) * 100);
      return `
        <div class="energy-bar-item">
          <span class="eb-name">${d.name}</span>
          <div class="eb-bar-wrap">
            <div class="eb-bar ${d.state ? 'active' : 'inactive'}"
                 style="width: ${pct}%"></div>
          </div>
          <span class="eb-watts">${d.watts > 0 ? d.watts + ' W' : 'OFF'}</span>
        </div>
      `;
    }).join('');
}

// ============================================================
// ACTIVITY LOGS
// ============================================================
async function fetchLogs() {
  const logs = await apiGet('/api/logs');
  const container = document.getElementById('logs-container');
  if (!logs || !container) return;

  if (!logs.length) {
    container.innerHTML = '<div class="loading-msg">No logs yet.</div>';
    return;
  }

  container.innerHTML = logs.map(log => {
    const isAI     = log.message.includes('[AI]');
    const isManual = log.message.includes('Manual');
    const cls  = isAI ? 'ai-log' : isManual ? 'manual-log' : '';
    const icon = isAI ? 'psychology' : isManual ? 'touch_app' : 'info';
    const icls = isAI ? 'log-ai'     : isManual ? 'log-manual' : 'log-system';

    return `
      <div class="log-entry ${cls}">
        <span class="material-icons-round log-icon ${icls}">${icon}</span>
        <span class="log-text">${escapeHtml(log.message)}</span>
        <span class="log-time">${log.timestamp || ''}</span>
      </div>
    `;
  }).join('');
}

// ============================================================
// UTILITIES
// ============================================================
function escapeHtml(str) {
  return str
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;');
}

// ============================================================
// AUTO-REFRESH (every 15 seconds)
// ============================================================
setInterval(() => {
  // Determine active section
  const activeSection = document.querySelector('.section.active');
  if (!activeSection) return;
  const id = activeSection.id.replace('section-', '');

  if (id === 'dashboard') fetchDashboard();
  if (id === 'devices')   fetchDevices();
  if (id === 'sensors')   fetchSensors();
  if (id === 'energy')    fetchEnergy();
  if (id === 'logs')      fetchLogs();
}, 15000);

// ============================================================
// INITIAL LOAD
// ============================================================
document.addEventListener('DOMContentLoaded', () => {
  fetchDashboard();
});
