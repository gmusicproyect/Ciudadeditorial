import "./style.css";
import bookData from "./book-days.json";

const STORAGE_KEY = "dias365:diario:v2";
const LEGACY_STORAGE_KEY = "dias365:progress:v1";
const { book, days, categorias = [] } = bookData;

/** Top-level library catalog (categories → books). Chapter tags stay inside the book. */
const LIBRARY = [
  {
    id: "habitos",
    name: "Hábitos",
    books: [
      {
        title: book.title,
        author: book.author,
        href: "#/libro",
        cover: "habitos",
      },
    ],
  },
];

const MONTHS = {
  enero: 1,
  febrero: 2,
  marzo: 3,
  abril: 4,
  mayo: 5,
  junio: 6,
  julio: 7,
  agosto: 8,
  septiembre: 9,
  octubre: 10,
  noviembre: 11,
  diciembre: 12,
};

/** Map month-day → habit number from each day's fecha (fixed 365, no Feb 29). */
const DATE_TO_DIA = (() => {
  const map = new Map();
  for (const d of days) {
    const m = String(d.fecha || "").match(/^(\d+)\s+de\s+(\w+)$/i);
    if (!m) continue;
    const month = MONTHS[m[2].toLowerCase()];
    const day = Number(m[1]);
    if (month && day) map.set(`${month}-${day}`, d.dia);
  }
  return map;
})();

const state = {
  view: "home",
  day: null,
  categoryId: null,
  chapter: "all",
  query: "",
  diary: readDiary(),
};

function emptyDiary() {
  return {
    days: {},
    activeHabits: [],
    weekly: {},
    startedAt: new Date().toISOString().slice(0, 10),
    reviews: {},
  };
}

function normalizeDiary(parsed) {
  return {
    days: parsed.days && typeof parsed.days === "object" ? parsed.days : {},
    activeHabits: Array.isArray(parsed.activeHabits) ? parsed.activeHabits : [],
    weekly: parsed.weekly && typeof parsed.weekly === "object" ? parsed.weekly : {},
    startedAt: parsed.startedAt || new Date().toISOString().slice(0, 10),
    reviews: parsed.reviews && typeof parsed.reviews === "object" ? parsed.reviews : {},
  };
}

/** Copy progress:v1 completed flags into diario:v2 without deleting the legacy key. */
function migrateFromV1() {
  try {
    const raw = localStorage.getItem(LEGACY_STORAGE_KEY);
    if (!raw) return null;
    const parsed = JSON.parse(raw);
    let completed = {};
    if (parsed?.completed && typeof parsed.completed === "object") {
      completed = parsed.completed;
    } else if (parsed && typeof parsed === "object" && !parsed.bookTitle && !parsed.days) {
      completed = parsed;
    } else {
      return null;
    }
    const diary = emptyDiary();
    for (const [key, val] of Object.entries(completed)) {
      if (!val) continue;
      diary.days[String(key)] = {
        status: "done",
        reflexion: "",
        note: "",
        reviews: {},
      };
    }
    diary.migratedFrom = LEGACY_STORAGE_KEY;
    return diary;
  } catch {
    return null;
  }
}

function readDiary() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (raw) {
      return normalizeDiary(JSON.parse(raw));
    }
    const migrated = migrateFromV1();
    if (migrated) {
      try {
        localStorage.setItem(
          STORAGE_KEY,
          JSON.stringify({ ...migrated, updatedAt: new Date().toISOString() }),
        );
      } catch {
        /* ignore quota */
      }
      return migrated;
    }
    return emptyDiary();
  } catch {
    return emptyDiary();
  }
}

function saveDiary() {
  try {
    localStorage.setItem(
      STORAGE_KEY,
      JSON.stringify({ ...state.diary, updatedAt: new Date().toISOString() }),
    );
  } catch {
    /* ignore quota */
  }
}

/** Read-only peek — never invent empty day rows (keeps export clean). */
function peekDayEntry(n) {
  return state.diary.days[String(n)] || null;
}

function dayEntry(n) {
  const key = String(n);
  if (!state.diary.days[key]) {
    state.diary.days[key] = {
      status: null,
      reflexion: "",
      note: "",
      reviews: {},
    };
  }
  return state.diary.days[key];
}

function dayByNumber(n) {
  return days.find((d) => d.dia === Number(n));
}

/**
 * Map calendar date → habit day via fecha fields.
 * Leap-day Feb 29 uses Feb 28's habit so the 365 calendar never shifts.
 */
function todayLesson() {
  const now = new Date();
  let month = now.getMonth() + 1;
  let day = now.getDate();
  if (month === 2 && day === 29) day = 28;
  const dia = DATE_TO_DIA.get(`${month}-${day}`);
  return (dia && dayByNumber(dia)) || days[0];
}

function closedStreak() {
  let streak = 0;
  const today = todayLesson().dia;
  let n = today;
  const todayStatus = peekDayEntry(n)?.status;
  // Don't zero the streak all day just because today is still open.
  if (todayStatus !== "done" && todayStatus !== "missed") {
    n = today - 1;
  }
  for (; n >= 1; n -= 1) {
    const st = peekDayEntry(n)?.status;
    if (st === "done" || st === "missed") streak += 1;
    else break;
  }
  return streak;
}

function doneCount() {
  return Object.values(state.diary.days).filter((d) => d.status === "done").length;
}

function needsWeeklyReview() {
  const today = new Date();
  if (today.getDay() === 0) return true;
  const start = new Date(`${state.diary.startedAt}T12:00:00`);
  const daysSince = Math.floor((today - start) / (1000 * 60 * 60 * 24));
  return daysSince > 0 && daysSince % 7 === 0;
}

function weekDaysAround(anchorDia) {
  const end = anchorDia;
  const start = Math.max(1, end - 6);
  return days.filter((d) => d.dia >= start && d.dia <= end);
}

function categoryById(id) {
  return LIBRARY.find((c) => c.id === id) || null;
}

function parseRoute() {
  const hash = location.hash.replace(/^#\/?/, "");
  state.categoryId = null;
  if (!hash || hash === "home" || hash === "biblioteca") {
    state.view = "home";
    state.day = null;
    return;
  }
  const cat = hash.match(/^categoria\/([a-z0-9-]+)/i);
  if (cat) {
    state.view = "category";
    state.categoryId = cat[1].toLowerCase();
    state.day = null;
    return;
  }
  if (hash === "calendario" || hash.startsWith("calendario?")) {
    state.view = "calendar";
    state.day = null;
    return;
  }
  if (hash === "semanal") {
    state.view = "weekly";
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
  return String(str ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function nav(active) {
  const links = [
    ["home", "Biblioteca", "home"],
    ["calendario", "Calendario", "calendar"],
    ["semanal", "Semanal", "weekly"],
    ["libro", "El libro", "book"],
  ];
  return `
    <header class="topnav shell">
      <a class="brand-mark" href="#/home" aria-label="Libros 365 biblioteca">Libros 365 <span>biblioteca</span></a>
      ${active === "home" ? "" : `<nav class="nav-links" aria-label="Principal">
        ${links
          .map(
            ([href, label, key]) =>
              `<a href="#/${href}" ${active === key ? 'aria-current="page"' : ""}>${label}</a>`,
          )
          .join("")}
      </nav>`}
    </header>
  `;
}

function statusClass(status) {
  if (status === "done") return "done";
  if (status === "missed") return "missed";
  return "open";
}

function bookCover({ title, author, cover }) {
  return `
    <span class="book-cover cover-${escapeHtml(cover)}">
      <span class="cover-title">${escapeHtml(title)}</span>
      ${cover === "habitos" ? `
        <svg class="cover-art" viewBox="0 0 180 100" fill="none" aria-hidden="true">
          <circle cx="118" cy="34" r="24" fill="#ee9864"/>
          <path d="M0 91C28 91 35 63 62 63S95 79 118 73 150 48 180 48V100H0Z" fill="#387561"/>
          <path d="M0 100C35 100 46 77 73 77S104 91 127 84 158 63 180 63V100Z" fill="#215342"/>
          <path d="M0 99C34 105 46 86 72 86S106 100 130 92 158 74 180 74" stroke="#a6c6a6"/>
          <path d="M78 26v12m-6-6h12M152 12v8m-4-4h8" stroke="#f3e2c0" stroke-linecap="round"/>
        </svg>` : ""}
      <span class="cover-author">${escapeHtml(author)}</span>
    </span>
  `;
}

function renderShelf(category = null) {
  const categories = category ? [category] : LIBRARY;
  return `
    ${nav("home")}
    <main class="shell library">
      <h1>${category ? escapeHtml(category.name) : "Biblioteca"}</h1>
      <nav class="filters library-filters" aria-label="Categorías">
        <a class="chip" href="#/home" ${category ? "" : 'aria-current="page"'}>Todas</a>
        ${LIBRARY.map((item) => `
          <a class="chip" href="#/categoria/${escapeHtml(item.id)}"
            ${item === category ? 'aria-current="page"' : ""}>${escapeHtml(item.name)}</a>
        `).join("")}
      </nav>
      <ul class="bookshelf" aria-label="Libros">
        ${categories.flatMap((item) => item.books.map((entry) => `
          <li>
            <a class="shelf-book" href="${escapeHtml(entry.href)}" data-shelf-book>
              ${bookCover(entry)}
            </a>
          </li>
        `)).join("")}
      </ul>
    </main>
  `;
}

function renderCategory() {
  const category = categoryById(state.categoryId);
  if (category) return renderShelf(category);
  return `
    ${nav("home")}
    <main class="panel shell">
      <p class="empty">No encontramos esa categoría.</p>
      <a class="btn btn-ghost" href="#/home">Volver a la biblioteca</a>
    </main>
  `;
}

function repasoCard(current) {
  const targets = [current.dia - 7, current.dia - 30].filter((n) => n >= 1);
  const items = targets
    .map((n) => dayByNumber(n))
    .filter((d) => d && !d.pendiente && d.repaso);
  if (!items.length) return "";
  return `
    <aside class="repaso-card" aria-label="Repaso espaciado">
      <p class="meta">Repaso</p>
      ${items
        .map((d) => {
          const entry = dayEntry(current.dia);
          const mark = entry.reviews?.[String(d.dia)] || null;
          return `
            <div class="repaso-item" data-repaso-for="${d.dia}">
              <p class="repaso-title">${escapeHtml(d.titulo)}</p>
              <p class="repaso-q">${escapeHtml(d.repaso)}</p>
              <div class="btn-pair">
                <button type="button" class="btn btn-ghost btn-sm" data-repaso-day="${current.dia}" data-habit="${d.dia}" data-value="keep" aria-pressed="${mark === "keep"}">Lo sigo haciendo</button>
                <button type="button" class="btn btn-ghost btn-sm" data-repaso-day="${current.dia}" data-habit="${d.dia}" data-value="left" aria-pressed="${mark === "left"}">Lo dejé</button>
              </div>
            </div>`;
        })
        .join("")}
    </aside>
  `;
}

function lessonView(day) {
  if (!day) {
    return `
      ${nav("calendar")}
      <section class="panel shell"><p class="empty">No encontramos ese día.</p>
      <a class="btn btn-ghost" href="#/calendario">Volver al calendario</a></section>
    `;
  }

  if (day.pendiente) {
    const prev = day.dia > 1 ? day.dia - 1 : null;
    const next = day.dia < book.totalDays ? day.dia + 1 : null;
    return `
      ${nav("calendar")}
      <section class="panel shell">
        <p class="meta">Día ${day.dia} de ${book.totalDays} · ${escapeHtml(day.fecha)}
          <span class="cat-chip">${escapeHtml(day.categoria)}</span>
        </p>
        <h1 class="lesson-title">${escapeHtml(day.titulo)}</h1>
        <p class="empty">Este día aún no está disponible. Vuelve más tarde o elige otro del calendario.</p>
        <div class="day-nav">
          ${prev ? `<a class="btn btn-ghost" href="#/dia/${prev}">← Día anterior</a>` : ""}
          ${next ? `<a class="btn btn-ghost" href="#/dia/${next}">Día siguiente →</a>` : ""}
        </div>
        <p class="source-line">${escapeHtml(day.fuente)}</p>
      </section>
    `;
  }

  const entry = dayEntry(day.dia);
  const prev = day.dia > 1 ? day.dia - 1 : null;
  const next = day.dia < book.totalDays ? day.dia + 1 : null;

  return `
    ${nav("calendar")}
    <section class="panel shell lesson-shell">
      ${repasoCard(day)}
      <header class="lesson-head">
        <p class="meta">Día ${day.dia} de ${book.totalDays} · ${escapeHtml(day.fecha)}
          <span class="cat-chip">${escapeHtml(day.categoria)}</span>
        </p>
        <h1 class="lesson-title">${escapeHtml(day.titulo)}</h1>
      </header>

      <section class="block">
        <h3>Entender</h3>
        <p class="idea">${escapeHtml(day.idea)}</p>
        <p>${escapeHtml(day.por_que)}</p>
      </section>

      <section class="block">
        <h3>Reflexionar</h3>
        <p class="prompt">${escapeHtml(day.reflexion)}</p>
        <blockquote class="verse">
          <p>${escapeHtml(day.versiculo_texto)}</p>
          <cite>${escapeHtml(day.versiculo_ref)}</cite>
        </blockquote>
        <p class="bridge">${escapeHtml(day.versiculo_puente)}</p>
        <label class="field">
          <span>Tu respuesta</span>
          <textarea data-field="reflexion" data-day="${day.dia}" rows="3" placeholder="Opcional">${escapeHtml(entry.reflexion)}</textarea>
        </label>
      </section>

      <section class="block">
        <h3>Aplicar</h3>
        <div class="apply-card">
          <p><strong>Acción de hoy.</strong> ${escapeHtml(day.accion_hoy)}</p>
          <p><strong>Disparador.</strong> ${escapeHtml(day.disparador)}</p>
          <p class="trap"><strong>Error común.</strong> ${escapeHtml(day.error_comun)}</p>
        </div>
      </section>

      <section class="block close-block">
        <h3>Cerrar</h3>
        <p class="meta-inline">Pensado para la noche</p>
        <div class="btn-pair">
          <button type="button" class="btn btn-primary" data-close="${day.dia}" data-status="done" aria-pressed="${entry.status === "done"}">Lo hice</button>
          <button type="button" class="btn btn-ghost" data-close="${day.dia}" data-status="missed" aria-pressed="${entry.status === "missed"}">No pude hoy</button>
        </div>
        <label class="field">
          <span>¿Qué notaste?</span>
          <input type="text" data-field="note" data-day="${day.dia}" value="${escapeHtml(entry.note)}" placeholder="Opcional, una línea" />
        </label>
      </section>

      <div class="day-nav">
        ${prev ? `<a class="btn btn-ghost" href="#/dia/${prev}">← Día anterior</a>` : ""}
        ${next ? `<a class="btn btn-ghost" href="#/dia/${next}">Día siguiente →</a>` : ""}
      </div>

      <p class="source-line">${escapeHtml(day.fuente)}</p>
      <p class="source-line">Texto bíblico: Reina-Valera 1909 (dominio público).</p>
    </section>
  `;
}

function renderCalendar() {
  const q = state.query.trim().toLowerCase();
  const filtered = days.filter((d) => {
    if (state.chapter !== "all" && d.categoria !== state.chapter) return false;
    if (!q) return true;
    return (
      (d.titulo || "").toLowerCase().includes(q) ||
      String(d.dia).includes(q) ||
      (d.categoria || "").toLowerCase().includes(q)
    );
  });
  const chapters = ["all", ...(categorias.length ? categorias : [...new Set(days.map((d) => d.categoria))])];
  const today = todayLesson().dia;

  return `
    ${nav("calendar")}
    <section class="panel shell">
      <div class="panel-head">
        <div>
          <p class="meta">Calendario</p>
          <h1>365 días</h1>
          <p>Colores: hecho, no pude, sin marcar. Exporta tu diario cuando quieras.</p>
        </div>
        <div class="calendar-tools">
          <input class="search" type="search" placeholder="Buscar hábito" value="${escapeHtml(state.query)}" data-search />
          <button type="button" class="btn btn-ghost" data-export>Exportar mi diario</button>
        </div>
      </div>
      <div class="filters" role="group" aria-label="Categorías">
        ${chapters
          .map((c) => {
            const label = c === "all" ? "Todas" : c;
            return `<button class="chip" data-chapter="${escapeHtml(c)}" aria-pressed="${state.chapter === c}">${escapeHtml(label)}</button>`;
          })
          .join("")}
      </div>
      <div class="legend">
        <span class="lg done">Hecho</span>
        <span class="lg missed">No pude</span>
        <span class="lg open">Sin marcar</span>
      </div>
      ${
        filtered.length === 0
          ? `<p class="empty">Ningún día coincide.</p>`
          : `<div class="day-grid">
            ${filtered
              .map((d) => {
                const st = peekDayEntry(d.dia)?.status;
                return `<a class="day-cell ${statusClass(st)} ${d.dia === today ? "today" : ""} ${d.pendiente ? "pending" : ""}" href="#/dia/${d.dia}">
                  <span class="n">${d.dia}</span>
                  <span class="t">${escapeHtml(d.titulo)}</span>
                  <span class="d">${escapeHtml(d.fecha)}</span>
                </a>`;
              })
              .join("")}
          </div>`
      }
    </section>
  `;
}

function renderWeekly() {
  const anchor = todayLesson().dia;
  const week = weekDaysAround(anchor);
  const key = `w-${week[0]?.dia || 1}-${week[week.length - 1]?.dia || 7}`;
  const saved = state.diary.weekly[key] || { keep: null, hard: "" };

  return `
    ${nav("weekly")}
    <section class="panel shell">
      <div class="panel-head">
        <div>
          <p class="meta">Revisión semanal</p>
          <h1>Días ${week[0]?.dia || "—"}–${week[week.length - 1]?.dia || "—"}</h1>
          <p>Mira la semana, elige un hábito activo y nombra lo que más costó.</p>
        </div>
      </div>
      <ul class="week-list">
        ${week
          .map((d) => {
            const st = peekDayEntry(d.dia)?.status;
            const label = st === "done" ? "hecho" : st === "missed" ? "no pude" : "sin marcar";
            return `<li>
              <a href="#/dia/${d.dia}"><strong>Día ${d.dia}</strong> ${escapeHtml(d.titulo)}</a>
              <span class="pill ${statusClass(st)}">${label}</span>
            </li>`;
          })
          .join("")}
      </ul>
      <label class="field">
        <span>¿Con cuál hábito te quedas esta semana?</span>
        <select data-weekly-keep data-week="${key}">
          <option value="">Elige un día</option>
          ${week
            .filter((d) => !d.pendiente)
            .map(
              (d) =>
                `<option value="${d.dia}" ${String(saved.keep) === String(d.dia) ? "selected" : ""}>Día ${d.dia} · ${escapeHtml(d.titulo)}</option>`,
            )
            .join("")}
        </select>
      </label>
      <label class="field">
        <span>¿Cuál te costó más y por qué?</span>
        <textarea data-weekly-hard data-week="${key}" rows="3" placeholder="Texto libre">${escapeHtml(saved.hard || "")}</textarea>
      </label>
    </section>
  `;
}

function renderBook() {
  const today = todayLesson();
  const streak = closedStreak();
  const counts = new Map();
  for (const d of days) counts.set(d.categoria, (counts.get(d.categoria) || 0) + 1);
  const actives = state.diary.activeHabits
    .map((n) => dayByNumber(n))
    .filter(Boolean)
    .slice(0, 5);
  return `
    ${nav("book")}
    <main class="shell book-page">
      <p class="meta"><a class="crumb" href="#/categoria/habitos">Hábitos</a></p>
      <div class="book-layout">
        <div class="book-art" aria-hidden="true">${bookCover(LIBRARY[0].books[0])}</div>
        <div>
          <h1 tabindex="-1">365 Hábitos</h1>
          <p class="book-byline">${escapeHtml(book.title)} · ${escapeHtml(book.author)}</p>
          <p>Recorre el libro en un año, con un hábito para practicar cada día.</p>
          <article class="today-card">
            <p class="meta">Hoy · ${escapeHtml(today.fecha)} · día ${today.dia}</p>
            <h2 class="today-title">${escapeHtml(today.titulo)}</h2>
            <div class="cta-row">
              <a class="btn btn-primary" href="#/dia/${today.dia}">Abrir el día de hoy</a>
              <a class="btn btn-ghost" href="#/calendario">Ver calendario</a>
              ${needsWeeklyReview() ? `<a class="btn btn-ghost" href="#/semanal">Revisión semanal</a>` : ""}
            </div>
            <div class="stat-row">
              <div class="stat"><strong>${streak}</strong><span>racha cerrada</span></div>
              <div class="stat"><strong>${doneCount()}</strong><span>días hechos</span></div>
            </div>
          </article>
        </div>
      </div>
      <p class="meta chapter-meta">Temas del libro · filtrables en el calendario</p>
      <ul class="chapter-list">
        ${[...counts.entries()]
          .map(([name, count]) => `<li><span>${escapeHtml(name)}</span><span>${count} días</span></li>`)
          .join("")}
      </ul>
      ${
        actives.length
          ? `<div class="book-actives">
              <p class="meta">Hábitos activos</p>
              <ul class="active-list">
                ${actives
                  .map(
                    (d) =>
                      `<li><a href="#/dia/${d.dia}"><strong>Día ${d.dia}</strong> ${escapeHtml(d.titulo)}</a></li>`,
                  )
                  .join("")}
              </ul>
            </div>`
          : ""
      }
    </main>
  `;
}

function render() {
  parseRoute();
  const root = document.querySelector("#app");
  let html = "";
  if (state.view === "home") html = renderShelf();
  else if (state.view === "category") html = renderCategory();
  else if (state.view === "book") html = renderBook();
  else if (state.view === "calendar") html = renderCalendar();
  else if (state.view === "weekly") html = renderWeekly();
  else if (state.view === "day") html = lessonView(dayByNumber(state.day));
  root.innerHTML = html;
}

function exportDiary() {
  const blob = new Blob([JSON.stringify(state.diary, null, 2)], {
    type: "application/json",
  });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `365-dias-diario-${new Date().toISOString().slice(0, 10)}.json`;
  a.click();
  URL.revokeObjectURL(url);
}

let shelfSelection = null;

document.addEventListener("click", (e) => {
  const shelfBook = e.target.closest("[data-shelf-book]");
  if (shelfBook && !e.defaultPrevented && e.button === 0 &&
      !e.metaKey && !e.ctrlKey && !e.shiftKey && !e.altKey) {
    shelfSelection = {
      hash: shelfBook.hash,
      cover: shelfBook.querySelector(".book-cover"),
    };
    return;
  }

  const closeBtn = e.target.closest("[data-close]");
  if (closeBtn) {
    const n = closeBtn.getAttribute("data-close");
    const status = closeBtn.getAttribute("data-status");
    const entry = dayEntry(n);
    entry.status = entry.status === status ? null : status;
    saveDiary();
    render();
    return;
  }

  const repaso = e.target.closest("[data-repaso-day]");
  if (repaso) {
    const dayN = repaso.getAttribute("data-repaso-day");
    const habit = repaso.getAttribute("data-habit");
    const value = repaso.getAttribute("data-value");
    const entry = dayEntry(dayN);
    if (!entry.reviews) entry.reviews = {};
    entry.reviews[habit] = entry.reviews[habit] === value ? null : value;
    saveDiary();
    render();
    return;
  }

  if (e.target.closest("[data-export]")) {
    exportDiary();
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
    const pos = e.target.selectionStart;
    render();
    const input = document.querySelector("[data-search]");
    if (input) {
      input.focus();
      input.setSelectionRange(pos, pos);
    }
    return;
  }

  if (e.target.matches("[data-field]")) {
    const day = e.target.getAttribute("data-day");
    const field = e.target.getAttribute("data-field");
    dayEntry(day)[field] = e.target.value;
    saveDiary();
    return;
  }

  if (e.target.matches("[data-weekly-hard]")) {
    const key = e.target.getAttribute("data-week");
    if (!state.diary.weekly[key]) state.diary.weekly[key] = { keep: null, hard: "" };
    state.diary.weekly[key].hard = e.target.value;
    saveDiary();
  }
});

document.addEventListener("change", (e) => {
  if (e.target.matches("[data-weekly-keep]")) {
    const key = e.target.getAttribute("data-week");
    const val = e.target.value ? Number(e.target.value) : null;
    if (!state.diary.weekly[key]) state.diary.weekly[key] = { keep: null, hard: "" };
    state.diary.weekly[key].keep = val;
    if (val && !state.diary.activeHabits.includes(val)) {
      state.diary.activeHabits.unshift(val);
      state.diary.activeHabits = state.diary.activeHabits.slice(0, 8);
    }
    saveDiary();
    render();
  }
});

window.addEventListener("hashchange", () => {
  const selection = shelfSelection;
  shelfSelection = null;
  const fromCover = selection?.hash === location.hash && selection.cover.isConnected
    ? selection.cover.getBoundingClientRect()
    : null;

  render();
  if (!fromCover) return;

  window.scrollTo({ top: 0, behavior: "instant" });
  document.querySelector(".book-page h1")?.focus({ preventScroll: true });

  const cover = document.querySelector(".book-art .book-cover");
  if (!cover?.animate || matchMedia("(prefers-reduced-motion: reduce)").matches) return;

  const destination = cover.getBoundingClientRect();
  cover.animate([
    {
      transform: `translate(${fromCover.left - destination.left}px, ${fromCover.top - destination.top}px)
        scale(${fromCover.width / destination.width})`,
    },
    { transform: "none" },
  ], { duration: 420, easing: "cubic-bezier(0.22, 1, 0.36, 1)" });
});

if (!location.hash) location.hash = "#/home";
else render();
