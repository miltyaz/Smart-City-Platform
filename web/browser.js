// Онлайн-версия (GitHub Pages): запускает Python-код проекта прямо в браузере через Pyodide.
// Используются те же файлы city/*.py, что и в локальной версии.
const PYODIDE_URL = window.PYODIDE_URL || 'https://cdn.jsdelivr.net/npm/pyodide@314.0.8/';
const PY_FILES = ['devices.py', 'factory.py', 'proxy.py', 'decorators.py', 'incidents.py', 'system.py', 'api.py'];

function setStatus(text) {
  const el = document.getElementById('loadingText');
  if (el) el.textContent = text;
}

function loadScript(src) {
  return new Promise((resolve, reject) => {
    const s = document.createElement('script');
    s.src = src;
    s.onload = resolve;
    s.onerror = () => reject(new Error('Не удалось загрузить ' + src));
    document.head.appendChild(s);
  });
}

async function start() {
  setStatus('Загрузка Python в браузер…');
  await loadScript(PYODIDE_URL + 'pyodide.js');
  const pyodide = await loadPyodide({ indexURL: PYODIDE_URL });

  setStatus('Загрузка кода платформы…');
  pyodide.FS.mkdirTree('/home/pyodide/city');
  // __init__.py создаём здесь: GitHub Pages может не отдавать файлы, начинающиеся с «_»
  pyodide.FS.writeFile('/home/pyodide/city/__init__.py', '');
  for (const name of PY_FILES) {
    const res = await fetch('city/' + name);
    if (!res.ok) throw new Error('Не найден файл city/' + name);
    pyodide.FS.writeFile('/home/pyodide/city/' + name, await res.text());
  }
  pyodide.runPython(`
import json, sys
sys.path.insert(0, "/home/pyodide")
from city.system import CitySystem
from city.api import get_state, handle_post
system = CitySystem()

def js_state(user):
    code, data = get_state(system, user)
    return json.dumps(data, ensure_ascii=False)

def js_post(path, body):
    code, data = handle_post(system, path, json.loads(body))
    return json.dumps({"ok": code == 200, "json": data}, ensure_ascii=False)
`);
  const jsState = pyodide.globals.get('js_state');
  const jsPost = pyodide.globals.get('js_post');
  window.cityBackend = {
    async state(user) { return JSON.parse(jsState(user)); },
    async post(url, data) { return JSON.parse(jsPost(url, JSON.stringify(data))); },
  };

  await loadScript('web/app.js');
  document.getElementById('loading').remove();
}

start().catch((e) => {
  setStatus('Ошибка загрузки: ' + e.message + '. Обновите страницу.');
  console.error(e);
});
