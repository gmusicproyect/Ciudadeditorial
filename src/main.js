import "./style.css";
import bookData from "./book-days.json";

const STORAGE_KEY = "dias365:progress:v1";
const { book, days } = bookData;

const state = {
  view: "home",
  day: null,
  chapter: "all",
  query: "",
  completed: readCompletedMap(),
};

function readCompletedMap() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return {};
    const parsed = JSON.parse(raw);
    if (parsed?.completed && typeof parsed.completed === "object") {
      return parsed.completed;
    }
    if (parsed && typeof parsed === "object" && !parsed.bookTitle) {
      return parsed;
    }
  } catch {
    /* ignore */
  }
  return {};
}

function saveCompleted() {
  localStorage.setItem(
    STORAGE_KEY,
    JSON.stringify({
      bookTitle: book.title,
      completed: state.completed,
      updatedAt: new Date().toISOString(),
    }),
  );
}

function completedCount() {
  return Object.values(state.completed).filter(Boolean).length;
}

function isDone(dayNum) {
  return Boolean(state.completed[String(dayNum)]);
}

function toggleDone(dayNum) {
  const key = String(dayNum);
  state.completed[key] = !state.completed[key];
  saveCompleted();
  render();
}

function dayByNumber(n) {
  return days.find((d) => d.day === Number(n));
}

/** Prefer calendar date mapped to day-of-year (1..365), clamp leap day. */
function todayLesson() {
  const now = new Date();
  const start = new Date(now.getFullYear(), 0, 0);
  const diff = now - start;
  const oneDay = 1000 * 60 * 60 * 24;
  let doy = Math.floor(diff / oneDay);
  if (doy > 365) doy = 365;
  if (doy < 1) doy = 1;
  return dayByNumber(doy) || days[0];
}

function parseRoute() {
  const hash = location.hash.replace(/^#\/?/, "");
  if (!hash || hash === "home") {
    state.view = "home";
    state.day = null;
    return;
  }
  if (hash === "calendario" || hash.startsWith("calendario?")) {
    state.view = "calendar";
    state.day = null;
    return;
  }
  if (hash === "libro") {
    state.view = "book";
    state.day = null;
    return;
  }
  const m = hash.match(/^dia\/(\d+)/);
  if (m) {
    state.view = "day";
    state.day = Number(m[1]);
    return;
  }
  state.view = "home";
}

function escapeHtml(str) {
  return String(str)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function nav(active) {
  const links = [
    ["home", "Inicio", "home"],
    ["calendario", "Calendario", "calendar"],
    ["libro", "El libro", "book"],
  ];
  return `
    <header class="topnav shell">
      <a class="brand-mark" href="#/home" aria-label="365 Días inicio">365 Días <span>hábitos</span></a>
      <nav class="nav-links" aria-label="Principal">
        ${links
          .map(
            ([href, label, key]) =>
              `<a href="#/${href}" ${active === key ? 'aria-current="page"' : ""}>${label}</a>`,
          )
          .join("")}
      </nav>
    </header>
  `;
}

function progressBar() {
  const done = completedCount();
  const pct = Math.round((done / book.totalDays) * 100);
  return `
    <div class="progress-pill" aria-label="Progreso ${done} de ${book.totalDays}">
      <div class="progress-track"><div class="progress-fill" style="width:${pct}%"></div></div>
      <span>${done} / ${book.totalDays} días</span>
    </div>
  `;
}

function renderHome() {
  const today = todayLesson();
  return `
    ${nav("home")}
    <section class="hero shell">
      <div class="hero-atmosphere" aria-hidden="true"></div>
      <div class="hero-copy">
        <p class="hero-brand">365 <em>Días</em></p>
        <h2>Un hábito profundo, cada día del año.</h2>
        <p>Aprende el libro de Paulo Houch a ritmo humano: insight, acción de hoy y un tip para que se quede.</p>
        <div class="cta-row">
          <a class="btn btn-primary" href="#/dia/${today.day}">Abrir el día de hoy</a>
          <a class="btn btn-ghost" href="#/calendario">Ver calendario</a>
        </div>
        ${progressBar()}
      </div>
    </section>
    <footer class="footer shell">Basado en «${escapeHtml(book.title)}» · ${escapeHtml(book.author)}</footer>
  `;
}

function lessonView(day, activeNav) {
  if (!day) {
    return `
      ${nav(activeNav)}
      <section class="panel shell"><p class="empty">No encontramos ese día.</p>
      <a class="btn btn-ghost" href="#/calendario">Volver al calendario</a></section>
    `;
  }
  const done = isDone(day.day);
  const prev = day.day > 1 ? day.day - 1 : null;
  const next = day.day < book.totalDays ? day.day + 1 : null;
  return `
    ${nav(activeNav)}
    <section class="panel shell">
      <div class="panel-head">
        <div>
          <p class="meta">Día ${day.day} de ${book.totalDays} · ${escapeHtml(day.date)}</p>
          <h1 class="lesson-title">${escapeHtml(day.title)}</h1>
        </div>
        <p class="meta">${escapeHtml(day.chapter)}</p>
      </div>
      <article class="lesson">
        <div class="lesson-block">
          <h3>Frase clave · por qué importa</h3>
          <p>${escapeHtml(day.keyPhrase)}</p>
        </div>
        <div class="lesson-block">
          <h3>Cómo practicarlo hoy</h3>
          <p>${escapeHtml(day.howToImplement)}</p>
        </div>
        <div class="lesson-block">
          <h3>Tip para que se quede</h3>
          <p>${escapeHtml(day.habitTip)}</p>
        </div>
        <p class="meta">Fuente: ${escapeHtml(day.source)}</p>
        <div class="lesson-actions">
          <button class="btn btn-primary btn-check" data-toggle-day="${day.day}" aria-pressed="${done}">
            ${done ? "Completado ✓" : "Marcar como hecho"}
          </button>
          <div class="day-nav">
            ${prev ? `<a class="btn btn-ghost" href="#/dia/${prev}">← Día ${prev}</a>` : ""}
            ${next ? `<a class="btn btn-ghost" href="#/dia/${next}">Día ${next} →</a>` : ""}
          </div>
        </div>
      </article>
    </section>
    <footer class="footer shell">${progressBar()}</footer>
  `;
}

function chapterCounts() {
  const map = new Map();
  for (const d of days) {
    map.set(d.chapter, (map.get(d.chapter) || 0) + 1);
  }
  return [...map.entries()];
}

function renderBook() {
  const chapters = chapterCounts();
  return `
    ${nav("book")}
    <section class="panel shell">
      <div class="panel-head">
        <div>
          <p class="meta">Libro activo</p>
          <h1>${escapeHtml(book.title)}</h1>
          <p>${escapeHtml(book.overview)}</p>
        </div>
      </div>
      <div class="overview-grid">
        <div>
          <p class="overview-lead">${escapeHtml(book.author)}</p>
          <p>Original en portugués · interfaz y lecciones en español.</p>
          <div class="stat-row">
            <div class="stat"><strong>${book.totalDays}</strong><span>días / hábitos</span></div>
            <div class="stat"><strong>${completedCount()}</strong><span>completados</span></div>
            <div class="stat"><strong>${chapters.length}</strong><span>capítulos</span></div>
          </div>
        </div>
        <ul class="chapter-list" aria-label="Capítulos">
          ${chapters
            .map(
              ([name, count]) =>
                `<li><span>${escapeHtml(name)}</span><span>${count} días</span></li>`,
            )
            .join("")}
        </ul>
      </div>
    </section>
    <footer class="footer shell">
      <a class="btn btn-primary" href="#/dia/${todayLesson().day}">Ir al día de hoy</a>
    </footer>
  `;
}

function renderCalendar() {
  const q = state.query.trim().toLowerCase();
  const filtered = days.filter((d) => {
    if (state.chapter !== "all" && d.chapter !== state.chapter) return false;
    if (!q) return true;
    return (
      d.title.toLowerCase().includes(q) ||
      String(d.day).includes(q) ||
      d.chapter.toLowerCase().includes(q)
    );
  });
  const chapters = ["all", ...chapterCounts().map(([n]) => n)];
  const today = todayLesson().day;

  return `
    ${nav("calendar")}
    <section class="panel shell">
      <div class="panel-head">
        <div>
          <p class="meta">Calendario de hábitos</p>
          <h1>365 días</h1>
          <p>Marca lo completado. Filtra por capítulo o busca un hábito.</p>
        </div>
        <input class="search" type="search" placeholder="Buscar hábito…" value="${escapeHtml(state.query)}" data-search />
      </div>
      <div class="filters" role="group" aria-label="Capítulos">
        ${chapters
          .map((c) => {
            const label = c === "all" ? "Todos" : c;
            return `<button class="chip" data-chapter="${escapeHtml(c)}" aria-pressed="${state.chapter === c}">${escapeHtml(label)}</button>`;
          })
          .join("")}
      </div>
      ${
        filtered.length === 0
          ? `<p class="empty">Ningún día coincide con tu búsqueda.</p>`
          : `<div class="day-grid">
            ${filtered
              .map((d) => {
                const done = isDone(d.day);
                return `<a class="day-cell ${done ? "done" : ""} ${d.day === today ? "today" : ""}" href="#/dia/${d.day}">
                  <span class="n">${d.day}${done ? " ✓" : ""}</span>
                  <span class="t">${escapeHtml(d.title)}</span>
                  <span class="d">${escapeHtml(d.date)}</span>
                </a>`;
              })
              .join("")}
          </div>`
      }
    </section>
    <footer class="footer shell">${progressBar()}</footer>
  `;
}

function render() {
  parseRoute();
  const root = document.querySelector("#app");
  let html = "";
  if (state.view === "home") html = renderHome();
  else if (state.view === "book") html = renderBook();
  else if (state.view === "calendar") html = renderCalendar();
  else if (state.view === "day") html = lessonView(dayByNumber(state.day), "calendar");
  root.innerHTML = html;

  // animate progress fill after paint
  requestAnimationFrame(() => {
    root.querySelectorAll(".progress-fill").forEach((el) => {
      const w = el.style.width;
      el.style.width = "0";
      requestAnimationFrame(() => {
        el.style.width = w;
      });
    });
  });
}

document.addEventListener("click", (e) => {
  const toggle = e.target.closest("[data-toggle-day]");
  if (toggle) {
    toggleDone(toggle.getAttribute("data-toggle-day"));
    return;
  }
  const chip = e.target.closest("[data-chapter]");
  if (chip) {
    state.chapter = chip.getAttribute("data-chapter");
    render();
  }
});

document.addEventListener("input", (e) => {
  if (e.target.matches("[data-search]")) {
    state.query = e.target.value;
    // re-render but keep focus value via state
    const pos = e.target.selectionStart;
    render();
    const input = document.querySelector("[data-search]");
    if (input) {
      input.focus();
      input.setSelectionRange(pos, pos);
    }
  }
});

window.addEventListener("hashchange", render);

if (!location.hash) location.hash = "#/home";
else render();
