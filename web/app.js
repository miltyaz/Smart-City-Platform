// Простой клиент: берёт данные с сервера и рисует страницу.
// Локально данные отдаёт app.py, в онлайн-версии — Python в браузере (web/browser.js).
const backend = window.cityBackend || {
  async state(user) {
    const res = await fetch('/api/state?user=' + encodeURIComponent(user));
    return res.json();
  },
  async post(url, data) {
    const res = await fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data) });
    return { ok: res.ok, json: await res.json() };
  },
};
const $ = (id) => document.getElementById(id);
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
let user = localStorage.getItem('user') || 'arman';

function toast(text, good) {
  const t = $('toast');
  t.textContent = text;
  t.className = 'show ' + (good ? 'good' : 'bad');
  clearTimeout(t.timer);
  t.timer = setTimeout(() => (t.className = ''), 3500);
}

async function post(url, data) {
  const { ok, json } = await backend.post(url, { user, ...data });
  toast(json.message || json.error, ok);
  await load();
  return ok;
}

const sendCommand = (device, cmd, value) => post('/api/command', { device, command: cmd, value });

function deviceCard(d) {
  let extra = '';
  if (d.type === 'Светофор') {
    const map = { красный: 'red', жёлтый: 'yellow', зелёный: 'green' };
    extra = `<div class="lights">${['red', 'yellow', 'green'].map((c) =>
      `<button class="${c} ${map[d.value] === c ? 'active' : ''}" title="${c}" onclick="sendCommand('${d.id}','set_color','${c}')"></button>`).join('')}</div>`;
  }
  return `<div class="device ${d.on ? '' : 'off'}">
    <div class="top"><span class="id">${esc(d.id)}</span><span class="dot ${d.on ? 'on-dot' : 'off-dot'}" title="${d.on ? 'включено' : 'выключено'}"></span></div>
    <div class="type">${esc(d.type)}</div>
    <div class="loc">📍 ${esc(d.location)}</div>
    <div class="value">${esc(d.value)}</div>
    ${extra}
    <div class="btns">
      <button class="ghost" onclick="sendCommand('${d.id}','read')">Прочитать</button>
      <button class="ghost" onclick="sendCommand('${d.id}','${d.on ? 'off' : 'on'}')">${d.on ? 'Выключить' : 'Включить'}</button>
    </div>
  </div>`;
}

function showChain(route) {
  const boxes = $('chain').querySelectorAll('div');
  boxes.forEach((b) => (b.className = ''));
  route.forEach((step, i) => {
    if (!boxes[i]) return;
    setTimeout(() => (boxes[i].className = step.includes('принял') ? 'got' : 'pass'), i * 400);
  });
}

async function load() {
  const s = await backend.state(user);
  if (!$('user').options.length) $('user').innerHTML = s.users.map((u) => `<option value="${esc(u.name)}" ${u.name === user ? 'selected' : ''}>${esc(u.name)} — ${esc(u.role)}</option>`).join('');
  $('devices').innerHTML = s.devices.map(deviceCard).join('');
  $('journal').innerHTML = s.journal.length
    ? s.journal.map((r) => `<tr><td>${r.time}</td><td>${esc(r.user)}</td><td>${esc(r.device)}</td><td>${esc(r.command)}</td>
        <td class="${r.status === 'OK' ? 'ok' : 'deny'}">${r.status}</td><td>${esc(r.message)}</td></tr>`).join('')
    : '<tr><td colspan="6" class="empty">Пока пусто — выполните любую команду</td></tr>';
  $('incidents').innerHTML = s.incidents.map((i) =>
    `<li><b>${esc(i.text)}</b> (${esc(i.level)}) <span>${i.time}</span><br><span>${esc(i.route.join(' → '))}</span></li>`).join('');
}

$('user').onchange = (e) => { user = e.target.value; localStorage.setItem('user', user); load(); };

$('addForm').onsubmit = async (e) => {
  e.preventDefault();
  if (await post('/api/device', { kind: $('kind').value, location: $('location').value })) $('location').value = '';
};

$('incForm').onsubmit = async (e) => {
  e.preventDefault();
  const text = $('incText').value, level = $('incLevel').value;
  if (await post('/api/incident', { text, level })) {
    const s = await backend.state(user);
    showChain(s.incidents[0].route);
    $('incText').value = '';
  }
};

load();
setInterval(load, 5000); // показания датчиков обновляются каждые 5 секунд
