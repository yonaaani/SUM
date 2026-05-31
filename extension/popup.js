const SERVER = "http://localhost:5000";

const btnAnalyze = document.getElementById("btnAnalyze");
const btnToggle  = document.getElementById("btnToggle");
const btnClear   = document.getElementById("btnClear");
const statusEl   = document.getElementById("status");
const opacityEl  = document.getElementById("opacity");
const opacityVal = document.getElementById("opacityVal");

function setStatus(msg, cls = "") {
  statusEl.textContent = msg;
  statusEl.className = cls;
}

// Перевірка сервера при відкритті popup
fetch(SERVER + "/health", { signal: AbortSignal.timeout(2000) })
  .then(r => r.json())
  .then(d => setStatus(`Сервер: OK (${d.device})`, "ok"))
  .catch(() => setStatus("Сервер недоступний → запустіть server.py", "err"));

opacityEl.addEventListener("input", () => {
  const v = opacityEl.value;
  opacityVal.textContent = v + "%";
  sendToContent({ action: "setOpacity", value: v / 100 });
});

btnAnalyze.addEventListener("click", async () => {
  setStatus("Знімок сторінки...", "busy");
  btnAnalyze.disabled = true;

  try {
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });

    // знімок вкладки
    const dataUrl = await chrome.tabs.captureVisibleTab(tab.windowId, { format: "png" });

    setStatus("Аналіз SUM моделлю (~10 с)...", "busy");

    const resp = await fetch(SERVER + "/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ image: dataUrl }),
    });

    if (!resp.ok) throw new Error(await resp.text());
    const result = await resp.json();

    // відправити heatmap у content script
    await chrome.scripting.executeScript({
      target: { tabId: tab.id },
      func: (heatmap, opacity) => window.__sumShowHeatmap(heatmap, opacity),
      args: [result.heatmap, opacityEl.value / 100],
    });

    setStatus("Готово! Overlay активний.", "ok");
    btnToggle.textContent = "👁 Сховати overlay";
  } catch (e) {
    setStatus("Помилка: " + e.message, "err");
  } finally {
    btnAnalyze.disabled = false;
  }
});

btnToggle.addEventListener("click", async () => {
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  await chrome.scripting.executeScript({
    target: { tabId: tab.id },
    func: () => window.__sumToggle(),
  });
  btnToggle.textContent =
    btnToggle.textContent.includes("Сховати") ? "👁 Показати overlay" : "👁 Сховати overlay";
});

btnClear.addEventListener("click", async () => {
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  await chrome.scripting.executeScript({
    target: { tabId: tab.id },
    func: () => window.__sumClear(),
  });
  setStatus("Overlay видалено.", "");
  btnToggle.textContent = "👁 Сховати overlay";
});

function sendToContent(msg) {
  chrome.tabs.query({ active: true, currentWindow: true }, ([tab]) => {
    if (tab) chrome.scripting.executeScript({
      target: { tabId: tab.id },
      func: (m) => window.__sumMessage(m),
      args: [msg],
    });
  });
}
