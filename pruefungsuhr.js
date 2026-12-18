"use strict";

const byId = id => document.getElementById(id);
const form = byId("setup");
const minutes = byId("minutes");
const settings = byId("settings");
const startButton = byId("start");
const resetButton = byId("reset");
const projectButton = byId("project");
const extraFields = [byId("extra-a"), byId("extra-b")];
const presets = [...document.querySelectorAll("[data-minutes]")];
const tracksNode = byId("tracks");
const status = byId("announcement");
const template = byId("track-template");
const error = byId("error");
const percentFormat = new Intl.NumberFormat("de-DE", { maximumFractionDigits: 2 });
const phaseLabels = {
  ready: "Bereit",
  run: "Läuft",
  half: "Halbzeit erreicht",
  five: "Letzte 5 Minuten",
  end: "Zeit abgelaufen",
  paused: "Pausiert",
};

let tracks = [];
let mode = "ready";
let elapsed = 0;
let startedAt = 0;
let interval = null;

function timeText(seconds) {
  const hours = Math.floor(seconds / 3600);
  const mm = String(Math.floor(seconds / 60) % 60).padStart(2, "0");
  const ss = String(seconds % 60).padStart(2, "0");
  return hours ? `${hours}:${mm}:${ss}` : `${mm}:${ss}`;
}

function readTracks() {
  const base = minutes.valueAsNumber * 60;
  const result = [{ name: "Grundzeit", duration: base, tone: "base" }];
  for (const [index, input] of extraFields.entries()) {
    const raw = input.value.trim().replace(",", ".");
    const percent = Number(raw);
    const valid = raw === "" || (/^\d+(?:\.\d{1,2})?$/.test(raw) && percent <= 300);
    input.setCustomValidity(valid ? "" : "Bitte einen Zuschlag von 0 bis 300 % mit höchstens zwei Nachkommastellen eingeben.");
    if (!valid || percent === 0) continue;
    const name = `Zuschlag ${index === 0 ? "A" : "B"}`;
    const duration = Math.ceil(base * (10000 + Math.round(percent * 100)) / 10000);
    result.push({ name, duration, percent, tone: index === 0 ? "a" : "b" });
  }
  return result;
}

function renderSettings() {
  const entries = readTracks();
  presets.forEach(button => button.setAttribute("aria-pressed", String(button.dataset.minutes === minutes.value)));
  error.textContent = [...settings.querySelectorAll("input")]
    .filter(field => field.validity && !field.validity.valid)
    .map(field => field.validationMessage)[0] || "";
  error.hidden = error.textContent === "";
  startButton.disabled = !form.checkValidity();
  if (startButton.disabled) return false;
  tracks = entries.map(data => {
    const node = template.content.firstElementChild.cloneNode(true);
    node.dataset.tone = data.tone;
    node.querySelector("h2").textContent = data.name;
    const duration = timeText(data.duration);
    node.querySelector(".duration").textContent = data.percent === undefined
      ? `${duration} Gesamtzeit`
      : `+${percentFormat.format(data.percent)} % · ${duration} Gesamtzeit`;
    const five = node.querySelector(".five");
    if (data.duration > 300) {
      five.hidden = false;
      five.style.left = `${30000 / data.duration}%`;
    }
    const progress = node.querySelector("progress");
    progress.setAttribute("aria-label", `Verbleibender Zeitanteil · ${data.name}`);
    const clock = node.querySelector(".clock");
    clock.classList.toggle("long", data.duration >= 3600);
    return { ...data, node, clock, progress, state: node.querySelector(".state"), phase: "" };
  });
  tracksNode.replaceChildren(...tracks.map(track => track.node));
  update();
  return true;
}

function stopInterval() {
  window.clearInterval(interval);
  interval = null;
}

function updateControls() {
  const labels = { ready: "Starten", running: "Pausieren", paused: "Fortsetzen", ended: "Neu starten" };
  startButton.textContent = labels[mode];
  resetButton.disabled = mode === "ready";
  settings.disabled = mode !== "ready";
}

function update() {
  const totalElapsed = elapsed + (mode === "running" ? Math.max(0, Date.now() - startedAt) : 0);
  const announcements = [];
  let anyRemaining = false;
  for (const track of tracks) {
    const remaining = Math.max(0, track.duration - totalElapsed / 1000);
    const shown = timeText(Math.ceil(remaining));
    if (track.clock.textContent !== shown) track.clock.textContent = shown;
    track.progress.value = remaining / track.duration;
    anyRemaining ||= remaining > 0;
    let phase = "run";
    if (remaining === 0) phase = "end";
    else if (mode === "ready") phase = "ready";
    else if (mode === "paused") phase = "paused";
    else if (remaining <= 300) phase = "five";
    else if (remaining <= track.duration / 2) phase = "half";
    if (track.phase !== phase) {
      track.phase = phase;
      track.node.dataset.phase = phase;
      track.state.textContent = phaseLabels[phase];
      if (mode !== "ready") announcements.push(`${track.name}: ${phaseLabels[phase]}`);
    }
  }
  if (announcements.length) status.textContent = announcements.join(". ");
  if (!anyRemaining && mode === "running") {
    mode = "ended";
    stopInterval();
    updateControls();
  }
}

form.addEventListener("submit", event => {
  event.preventDefault();
  if (mode === "running") {
    elapsed += Math.max(0, Date.now() - startedAt);
    mode = "paused";
    stopInterval();
  } else {
    if (mode === "ready" && !renderSettings()) return;
    if (mode !== "paused") elapsed = 0;
    mode = "running";
    startedAt = Date.now();
    interval = window.setInterval(update, 125);
  }
  updateControls();
  update();
});

resetButton.addEventListener("click", () => {
  stopInterval();
  elapsed = 0;
  mode = "ready";
  status.textContent = "";
  updateControls();
  renderSettings();
  startButton.focus();
});

form.addEventListener("input", renderSettings);
for (const button of presets) {
  button.addEventListener("click", () => {
    minutes.value = button.dataset.minutes;
    renderSettings();
  });
}
document.addEventListener("visibilitychange", update);

function setProject(active) {
  document.body.classList.toggle("project", active);
  projectButton.setAttribute("aria-pressed", String(active));
  projectButton.textContent = active ? "Beameransicht verlassen" : "Beameransicht";
}

projectButton.addEventListener("click", async () => {
  const active = !document.body.classList.contains("project");
  setProject(active);
  try {
    if (active && document.documentElement.requestFullscreen) await document.documentElement.requestFullscreen();
    if (!active && document.fullscreenElement) await document.exitFullscreen();
  } catch {
    // The projected layout also works in a normal browser window.
  }
});
document.addEventListener("fullscreenchange", () => setProject(Boolean(document.fullscreenElement)));
document.addEventListener("keydown", event => {
  if (event.key === "Escape" && !document.fullscreenElement) setProject(false);
});

renderSettings();
