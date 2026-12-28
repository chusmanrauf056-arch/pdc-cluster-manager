// Shared client-side helper: every page talks to the REST API through api()

async function api(method, url, body = null) {
  const options = { method: method, headers: { "Accept": "application/json" } };
  if (body !== null) {
    options.headers["Content-Type"] = "application/json";
    options.body = JSON.stringify(body);
  }
  const start = performance.now();
  const res = await fetch(url, options);
  const ms = Math.round(performance.now() - start);
  let data = null;
  try { data = await res.json(); } catch { data = { error: "Response was not JSON" }; }
  const result = { ok: res.ok, status: res.status, statusText: res.statusText, data, method, url, body, ms };
  showLog(result);
  return result;
}

function showLog(r) {
  const line = document.getElementById("log-line");
  const out = document.getElementById("log-body");
  if (!line || !out) return;
  line.innerHTML = `<b class="m m-${r.method}">${r.method}</b> <code>${esc(r.url)}</code>
    &rarr; <b class="${r.ok ? "s-ok" : "s-err"}">${r.status} ${esc(r.statusText || "")}</b>
    <span class="hint">${r.ms} ms</span>`;
  let text = "";
  if (r.body) text += "// Request body sent to server\n" + JSON.stringify(r.body, null, 2) + "\n\n";
  text += "// JSON response from server\n" + JSON.stringify(r.data, null, 2);
  out.textContent = text;
}

function showLogText(t) {
  const line = document.getElementById("log-line");
  if (line) line.textContent = t;
}

function showMsg(text, ok) {
  const m = document.getElementById("msg");
  if (!m) return;
  m.textContent = text;
  m.className = "msg " + (ok ? "ok" : "err");
}

function badge(s) { return `<span class="badge b-${s}">${s}</span>`; }

function esc(v) {
  return String(v ?? "").replace(/[&<>"']/g, c =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}
