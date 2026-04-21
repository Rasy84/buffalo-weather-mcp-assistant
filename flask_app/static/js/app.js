const chatLog = document.getElementById("chat-log");
const form = document.getElementById("chat-form");
const input = document.getElementById("msg-input");
const btnClear = document.getElementById("btn-clear");
const btnAskStation = document.getElementById("btn-ask-station");
const suggestionsQuick = document.getElementById("suggestions-quick");
const suggestionsGroups = document.getElementById("suggestions-groups");

/** [label, full question] — everything also appears under “All shortcuts”. */
const PROMPT_GROUPS = [
  {
    title: "Numbers & totals",
    items: [
      ["Total precipitation", "What is the total precipitation?"],
      ["Total snow", "What is the total snow?"],
      ["Rainy days", "How many rainy days are there?"],
      ["Snowy days", "How many snowy days are there?"],
      ["No rain days", "How many days had no rain?"],
      ["No snow days", "How many days had no snow?"],
    ],
  },
  {
    title: "Lookups",
    items: [
      ["Weather on 2026-03-10", "What is the weather on 2026-03-10?"],
      ["Highest precipitation", "Which day had the highest precipitation?"],
      ["Date range", "What is the date range of the dataset?"],
      ["Station / map", "Where is the weather station on the map?"],
      ["Coordinates", "What are the latitude and longitude of the station?"],
    ],
  },
  {
    title: "Charts",
    items: [
      ["Precipitation trend", "Show precipitation trend"],
      ["Snow trend", "Show snow trend"],
      ["Rainy vs dry days", "Show rainy vs non-rainy"],
      ["Snow day chart", "Show snow day"],
      ["Snowy vs no snow", "Show snowy vs non-snowy"],
      ["Rain chart", "Show rain chart"],
    ],
  },
  {
    title: "Help",
    items: [["What can I ask?", "help"]],
  },
];

const QUICK_PROMPTS = [
  ["Total rain", "What is the total precipitation?"],
  ["Snow total", "What is the total snow?"],
  ["Rainy days", "How many rainy days are there?"],
  ["Weather 3/10", "What is the weather on 2026-03-10?"],
  ["Rain chart", "Show rain chart"],
  ["Snow day", "Show snow day"],
  ["Map", "Where is the weather station?"],
  ["Help", "help"],
];

function formatAssistantHtml(text) {
  let html = escapeHtml(text);
  html = html.replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");
  html = html.replace(/\[([^\]]+)\]\((https?:[^)\s]+)\)/g, (_, label, href) => {
    return `<a href="${href}" target="_blank" rel="noopener noreferrer" class="inline-link">${escapeHtml(label)}</a>`;
  });
  html = html.replace(/\n/g, "<br />");
  html = html.replace(/^\[Tool: (.+?)\](<br \/>)?/m, (_, tool) => {
    return `<span class="badge-tool">${escapeHtml(tool)}</span><br />`;
  });
  return html;
}

function escapeHtml(s) {
  const d = document.createElement("div");
  d.textContent = s;
  return d.innerHTML;
}

function appendUserMessage(text) {
  const wrap = document.createElement("div");
  wrap.className = "msg msg-user";
  wrap.innerHTML = `
    <span class="msg-meta">You</span>
    <div class="bubble">${escapeHtml(text)}</div>
  `;
  chatLog.appendChild(wrap);
  chatLog.scrollTop = chatLog.scrollHeight;
}

function appendTyping() {
  const id = "typing-" + Date.now();
  const wrap = document.createElement("div");
  wrap.className = "msg msg-assistant";
  wrap.id = id;
  wrap.innerHTML = `
    <span class="msg-meta">Assistant</span>
    <div class="bubble typing" aria-hidden="true"><span></span><span></span><span></span></div>
  `;
  chatLog.appendChild(wrap);
  chatLog.scrollTop = chatLog.scrollHeight;
  return id;
}

function removeNode(id) {
  document.getElementById(id)?.remove();
}

function appendAssistant(payload) {
  const wrap = document.createElement("div");
  const isErr = payload.kind === "error" || !payload.ok;
  wrap.className = `msg msg-assistant${isErr ? " msg-error" : ""}`;
  const inner = formatAssistantHtml(payload.message || "");
  let chartBlock = "";
  if (payload.chart_url) {
    chartBlock = `
      <div class="chart-wrap">
        <img src="${payload.chart_url}?t=${Date.now()}" alt="Generated chart" loading="lazy" />
      </div>
    `;
  }
  wrap.innerHTML = `
    <span class="msg-meta">Assistant</span>
    <div class="bubble">${inner}</div>
    ${chartBlock}
  `;
  chatLog.appendChild(wrap);
  chatLog.scrollTop = chatLog.scrollHeight;
}

async function sendMessage(text) {
  const t = text.trim();
  if (!t) return;

  appendUserMessage(t);
  input.value = "";

  const typingId = appendTyping();
  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: t }),
    });
    const data = await res.json();
    removeNode(typingId);
    appendAssistant(data);
  } catch (e) {
    removeNode(typingId);
    appendAssistant({
      ok: false,
      kind: "error",
      message: "[Tool: none]\n\n**Network error** — is the Flask server running?",
    });
  }
}

function makeChipButton(label, q) {
  const b = document.createElement("button");
  b.type = "button";
  b.className = "btn btn-chip";
  b.textContent = label;
  b.title = q;
  b.addEventListener("click", () => {
    input.value = q;
    sendMessage(q);
  });
  return b;
}

function buildPromptUI() {
  for (const [label, q] of QUICK_PROMPTS) {
    suggestionsQuick.appendChild(makeChipButton(label, q));
  }

  for (const group of PROMPT_GROUPS) {
    const title = document.createElement("h4");
    title.className = "suggest-group-title";
    title.textContent = group.title;
    suggestionsGroups.appendChild(title);
    const row = document.createElement("div");
    row.className = "suggestions suggestions-group-row";
    suggestionsGroups.appendChild(row);
    for (const [label, q] of group.items) {
      row.appendChild(makeChipButton(label, q));
    }
  }
}

async function initMap() {
  const el = document.getElementById("station-map");
  const meta = document.getElementById("map-meta");
  if (!el || typeof L === "undefined") {
    if (meta) meta.textContent = "Map library failed to load.";
    return;
  }
  try {
    const res = await fetch("/api/station");
    if (!res.ok) throw new Error("station api");
    const s = await res.json();
    meta.textContent = `${s.latitude.toFixed(5)}°, ${s.longitude.toFixed(5)}° · ${s.elevation_ft} ft`;
    const map = L.map("station-map", { scrollWheelZoom: false }).setView([s.latitude, s.longitude], 12);
    L.tileLayer("https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png", {
      attribution:
        '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> &copy; <a href="https://carto.com/attributions">CARTO</a>',
      subdomains: "abcd",
      maxZoom: 20,
    }).addTo(map);
    L.marker([s.latitude, s.longitude])
      .addTo(map)
      .bindPopup(
        `<strong>${escapeHtml(s.station_name)}</strong><br><span style="opacity:.85">${escapeHtml(s.station_id)}</span>`,
      )
      .openPopup();
    setTimeout(() => map.invalidateSize(), 250);
  } catch (e) {
    meta.textContent = "Could not load station data for the map.";
  }
}

form.addEventListener("submit", (e) => {
  e.preventDefault();
  sendMessage(input.value);
});

btnClear.addEventListener("click", () => {
  chatLog.innerHTML = "";
});

btnAskStation?.addEventListener("click", () => {
  const q = "Where is the weather station and what are its coordinates?";
  input.value = q;
  sendMessage(q);
});

buildPromptUI();
initMap();
