import { stack, thumb } from "./art.js";
const $ = (s) => document.querySelector(s),
  all = (s) => [...document.querySelectorAll(s)],
  get = (f) => fetch("data/" + f + ".json").then((r) => r.json());
const [{ units, sha, base }, { models: M, legend, as_of }, icons, technical] =
  await Promise.all(["book", "models", "icons", "technical"].map(get));
const main = $("main"),
  dialog = $("dialog"),
  html = (s) =>
    String(s ?? "")
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;"),
  I = (n) => icons[n],
  pad = (i) => String(i).padStart(2, "0"),
  store = (key, v) => {
    try {
      if (v === undefined)
        return JSON.parse(localStorage.getItem("asi-" + key));
      localStorage.setItem("asi-" + key, JSON.stringify(v));
    } catch {}
  },
  norm = (s) => s.toLowerCase().replace(/[^a-z0-9]/g, ""),
  name = (m) =>
    m.id
      .split("/")[1]
      .replace(/^gemma/, "Gemma")
      .replace(/^deepseek/, "DeepSeek"),
  button = (act, icon, title, cls = "icon") =>
    `<button class="${cls}" data-do="${act}" aria-label="${title}" title="${title}">${I(icon)}</button>`;
let route = [],
  timer,
  activeUnit,
  mode = store("mode") || "light",
  marks = store("bookmarks") || [];
const flash = (t) => {
  $("#toast").textContent = t;
  clearTimeout(timer);
  timer = setTimeout(() => ($("#toast").textContent = ""), 2600);
};
function popup(title, body) {
  dialog.innerHTML = `<div class="top"><h2>${title}</h2>${button("close", "x", "Close")}</div>${body}`;
  if (!dialog.open) dialog.showModal();
  dialog.scrollTop = 0;
}
function download(o, name) {
  let a = document.createElement("a");
  a.href = URL.createObjectURL(
    new Blob([JSON.stringify(o, null, 2)], { type: "application/json" }),
  );
  a.download = name + ".json";
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
const last = () => store("last") || "1/0",
  brand = `<a class="brand" href="#home"><img width="34" height="34" src="stack.svg" alt="">The ASI Stack</a>`;
function header() {
  document.documentElement.dataset.theme = mode;
  let links = ["Overview", "Reader", "Architectures", "Intelligence map"]
    .map((t, i) => {
      let k = ["home", "read", "compare", "map"][i];
      return `<a href="#${k + (i === 1 ? "/" + last() : "")}" ${route[0] === k ? 'aria-current="page"' : ""}>${t}</a>`;
    })
    .join("");
  $("header").innerHTML =
    `<div class="bar wrap">${brand}<nav>${links}</nav><div class="actions"><button class="search" data-do="search" aria-label="Search">${I("search")}<span>Search</span><kbd>⌘ K</kbd></button>${button("theme", mode === "dark" ? "sun" : "moon", "Switch theme")}${button("menu", "menu", "Navigation", "icon mobile")}</div></div>`;
  $("footer").innerHTML =
    `<div class="wrap top"><span>Corben Sorenson · <a href="https://github.com/corbensorenson/asi-stack-book/tree/${sha}" target="_blank">${sha.slice(0, 9)}</a></span><a href="${base}" target="_blank">Technical edition ${I("external-link")}</a><button data-do="agents">${I("terminal")} Agent resources</button></div>`;
}
function home() {
  const l = store("last");
  main.innerHTML = `<div class="cover"><div class="hero wrap"><div class="copy"><div class="eyebrow"><i></i>Interactive field guide</div><h1>The ASI Stack</h1><p>Explore the architectures, mechanisms, and open questions behind artificial superintelligence.</p><div class="row"><a class="btn primary" href="#read/${last()}">${I("book-open")} ${l ? "Continue" : "Start reading"}</a><button class="btn" data-do="agents">${I("square-terminal")} For agents</button></div></div>${stack()}</div></div>
 <div class="wrap portals"><h2>Explore the guide</h2><div class="tiles">${[
   [
     "Reader",
     "Follow the book from first principles to recursive improvement.",
     "26 units",
     "read/" + last(),
   ],
   [
     "Architecture explorer",
     "Compare model families, layer patterns and parameter counts.",
     "53 models",
     "compare",
   ],
   [
     "Intelligence map",
     "Trace connections between memory, planning, learning and more.",
     "26 concepts",
     "map",
   ],
 ]
   .map(
     ([t, p, n, url], i) =>
       `<a class="tile t${i}" href="#${url}"><div class="art">${thumb(i)}</div><div class="info"><small>${n}</small><h3>${t}</h3><p>${p}</p></div></a>`,
   )
   .join("")}</div></div>
 <div class="wrap investigations"><h2>Questions to investigate</h2>${[
   ["How can two 48-layer models differ?", "compare/27/33", "Gemma 3 & 4"],
   ["What makes a memory worth keeping?", "read/14", "Reader · 14"],
   [
     "When does a model reuse the same weights?",
     "compare/47/48",
     "Loop studies",
   ],
   ["Who checks the result of a plan?", "map/12", "Intelligence map"],
 ]
   .map(
     ([q, r, t]) =>
       `<a href="#${r}">${q}<span>${t} ${I("chevron-right")}</span></a>`,
   )
   .join("")}</div>`;
}
function agents() {
  popup(
    "For agents",
    `<a download class="btn primary" href="guide.json">${I("download")} Complete guide JSON</a><p>Download the same records used in this guide. Each Reader section includes its source URL and plain text. The map describes reading connections. Model records describe architecture, without performance guarantees.</p>${[
      ["agent-index", "Start here", "Index and usage"],
      ["data/book", "Reader directory", "26 units"],
      ["data/models", "Architecture data", "53 profiles"],
      ["data/map", "Intelligence map", "Nodes and edges"],
      ["data/technical", "Technical edition", "Source URLs"],
    ]
      .map(
        ([f, t, p]) =>
          `<a class="result" download href="${f}.json">${I("file-json")}<span>${t}<small>${p}</small></span>${I("download")}</a>`,
      )
      .join(
        "",
      )}<p>The complete file includes all 576 Reader sections, the map, architecture profiles and links to the technical edition. Private access applies to these files. Download a copy to use with an external agent. Cite the underlying chapter or checkpoint.</p><a class="btn" target="_blank" href="${base}agent-index.json">Public agent index ${I("external-link")}</a>`,
  );
}
const actions = {
  close: () => dialog.close(),
  agents,
  menu: () => $("nav").classList.toggle("open"),
  theme: () => {
    mode = mode === "light" ? "dark" : "light";
    store("mode", mode);
    header();
  },
};
document.addEventListener("click", (e) => {
  let el = e.target.closest("[data-do],a");
  if (!el) return;
  if (el.classList.contains("skip")) {
    e.preventDefault();
    main.focus();
    return;
  }
  if (el.tagName === "A") {
    if (!el.download) dialog.close();
    $("nav")?.classList.remove("open");
    return;
  }
  actions[el.dataset.do]?.(el);
});
dialog.onclick = (e) => {
  if (
    (e.target === dialog && e.clientX < dialog.getBoundingClientRect().left) ||
    (e.target === dialog && e.clientX > dialog.getBoundingClientRect().right)
  )
    dialog.close();
};
document.onkeydown = (e) => {
  if (e.key.toLowerCase() === "k" && (e.metaKey || e.ctrlKey)) {
    e.preventDefault();
    actions.search();
  }
  if (e.key === "Escape") $("nav")?.classList.remove("open");
};
async function render() {
  const old = route,
    oldY = scrollY;
  dialog.close();
  route = (location.hash.slice(1) || "home").split("/");
  if (!["read", "map", "compare", "home"].includes(route[0])) route = ["home"];
  header();
  window.onscroll = null;
  document.title =
    ({
      map: "Intelligence map · ",
      read: "Reader · ",
      compare: "Architecture explorer · ",
    }[route[0]] || "") + "The ASI Stack";
  window.scrollTo(0, 0);
  main.focus({ preventScroll: true });
  if (route[0] === "home") home();
  else if (route[0] === "read") await reader();
  else if (route[0] === "compare") {
    compare();
    if (old[0] === "compare" && oldY > 540) window.scrollTo(0, oldY);
  } else mapView();
}

const unitLinks = (id) =>
  units
    .map(
      (u) =>
        `<a class="unit ${id === u.id ? "current" : ""}" href="#read/${u.id}/0"><b>${pad(u.id)}</b>${html(u.title)}</a>`,
    )
    .join("");
const pathIndex = (s, len, f = 0) =>
  Number.isInteger(+s) && +s >= 0 && +s < len ? +s : f;
let readingAt = 0;
async function reader() {
  const id = pathIndex(route[1] - 1, units.length) + 1,
    prev = route;
  const u = await get("units/" + id);
  if (route !== prev) return;
  activeUnit = u;
  document.title = u.title + " · The ASI Stack";
  const sec = pathIndex(route[2], u.sections.length);
  const sectionLinks = u.sections
    .map(
      (s, j) =>
        `<button data-do="jump" data-id="${j}">${html(s.heading)}</button>`,
    )
    .join("");
  main.innerHTML = `<div class="track"></div><div class="reader">
 <aside class="rail"><div class="top"><strong>Contents</strong>${button("marks", "bookmark", "Saved passages")}</div>${unitLinks(id)}</aside>
 <div class="reading"><div class="tools top"><div class="row">${button("units", "library", "All units", "icon drawer")}<span class="micro">Unit ${pad(id)} / 26</span></div><div class="actions">${button("outline", "list", "In this unit", "icon jumpMenu")}${button("type", "type", "Reading settings")}${button("save", "bookmark", "Bookmark passage")}${button("share", "share-2", "Share or export passage")}</div></div>
 <h1>${html(u.title)}</h1><div class="subtitle">Corben Sorenson · ${Math.ceil(u.words / 230)} min read</div>
 <article>${u.sections.map((s, j) => `<section class="passage" id="s${j}"><h2>${html(s.heading)}</h2>${id === 19 && j === 14 ? `<a href="#compare/5/6" class="btn">${I("layers")} Compare the Qwen2 pair</a>` : ""}${s.html}</section>`).join("")}</article>
 <div class="row">${id > 1 ? `<a class="btn" href="#read/${id - 1}">Previous unit</a>` : ""}<a class="btn primary" href="${id < 26 ? "#read/" + (id + 1) : "#map/26"}">${id < 26 ? "Next unit" : "Intelligence map"}</a></div></div>
 <aside class="outline"><div class="related"><a href="#map/${id}">${I("waypoints")} Locate on map</a><a target="_blank" href="${u.url}">${I("external-link")} Original unit</a></div><strong>In this unit</strong>${sectionLinks}</aside></div>`;
  const jumps = all(".outline button"),
    parts = all(".passage");
  $(".rail").scrollTop = $(".current").offsetTop - 160;
  applyType();
  const track = () => {
    let idx = parts.findLastIndex((el) => el.getBoundingClientRect().top < 180);
    if (scrollY + innerHeight >= document.documentElement.scrollHeight - 5)
      idx = parts.length - 1;
    idx = Math.max(idx, 0);
    $(".track").style.width =
      (100 * scrollY) /
        Math.max(1, document.documentElement.scrollHeight - innerHeight) +
      "%";
    if (readingAt === idx) return;
    readingAt = idx;
    store("last", id + "/" + idx);
    $("nav a:nth-child(2)").href = "#read/" + last();
    if (
      location.hash.startsWith("#read/") &&
      location.hash !== "#read/" + last()
    )
      history.replaceState(null, "", "#read/" + last());
    jumps.forEach((el, j) => el.classList.toggle("active", idx === j));
    const box = $(".outline"),
      v = jumps[idx].getBoundingClientRect();
    if (v.top < 130 || v.bottom > innerHeight - 40)
      box.scrollTop = jumps[idx].offsetTop - 150;
    showMark();
  };
  actions.jump = (el) => {
    dialog.close();
    const idx = +el.dataset.id;
    if (idx === 0) window.scrollTo(0, 0);
    else parts[idx].scrollIntoView();
    track();
  };
  actions.outline = () =>
    popup(
      "In this unit",
      `<div class="related"><a href="#map/${id}">Locate on map</a><a href="${u.url}" target="_blank">Original unit</a></div><div class="jumpList">${sectionLinks}</div>`,
    );
  readingAt = -1;
  window.onscroll = track;
  await Promise.all(
    [...document.querySelectorAll("article img")].map((i) =>
      i.decode().catch(() => {}),
    ),
  );
  if (route === prev) actions.jump({ dataset: { id: sec } });
}
function showMark() {
  const el = $('[data-do="save"]'),
    active = marks.includes(last());
  el.classList.toggle("saved", active);
  el.setAttribute("aria-pressed", active);
}
function applyType() {
  const article = $("article");
  article.style.fontSize = (store("size") || 19) + "px";
  article.classList.toggle("sans", store("sans") || false);
}
Object.assign(actions, {
  type() {
    popup(
      "Reading settings",
      `<div class="row"><button class="btn" data-do="smaller">Smaller</button><button class="btn" data-do="bigger">Larger</button><button class="btn" data-do="face">${store("sans") ? "Use serif" : "Use sans serif"}</button></div><p>Settings, last section and bookmarks stay in this browser.</p>`,
    );
  },
  smaller() {
    store("size", Math.max(16, (store("size") || 19) - 1));
    applyType();
    dialog.close();
  },
  bigger() {
    store("size", Math.min(28, (store("size") || 19) + 1));
    applyType();
    dialog.close();
  },
  face() {
    store("sans", !store("sans"));
    applyType();
    dialog.close();
  },
  units() {
    popup(
      "Reader",
      `<button class="result" data-do="marks">${I("bookmark")} Saved passages</button>` +
        unitLinks(activeUnit.id),
    );
  },
  save() {
    let k = last(),
      added = !marks.includes(k);
    marks = added ? [...marks, k] : marks.filter((v) => v !== k);
    store("bookmarks", marks);
    showMark();
    flash(added ? "Passage saved" : "Bookmark removed");
  },
  marks() {
    popup(
      "Saved passages",
      marks
        .map((k) => {
          let [i, j] = k.split("/");
          return `<a class="result" href="#read/${k}"><span>${html(units[i - 1].sections[j].heading)}<small>Unit ${pad(i)} · ${html(units[i - 1].title)}</small></span></a>`;
        })
        .join("") ||
        "<p>Use the bookmark icon while reading to save a passage on this device.</p>",
    );
  },
  share() {
    let s = activeUnit.sections[readingAt];
    popup(
      "Share passage",
      `<p>${html(s.heading)}</p><button class="result" data-do="cite">${I("copy")} Copy source citation</button><button class="result" data-do="link">${I("share-2")} Copy private Reader link</button><button class="result" data-do="passage">${I("file-json")} Download passage for an agent</button><a class="result" href="${s.url}" target="_blank">${I("external-link")} Public source</a>`,
    );
  },
  cite() {
    const s = activeUnit.sections[readingAt];
    copyText(
      `Corben Sorenson, The ASI Stack, Reader ${activeUnit.id}, “${s.heading}”. ${s.url} (${sha.slice(0, 9)})`,
    );
  },
  link() {
    copyText(location.href);
  },
  passage() {
    download(
      {
        sha,
        title: activeUnit.title,
        unit: activeUnit.id,
        ...activeUnit.sections[readingAt],
      },
      "asi-passage",
    );
    dialog.close();
  },
});
async function copyText(s) {
  try {
    await navigator.clipboard.writeText(s);
    dialog.close();
    flash("Copied");
  } catch {
    popup("Copy text", `<textarea readonly>${html(s)}</textarea>`);
  }
}

const colors = {
  G: "#345ff1",
  L: "#1cb8b4",
  D: "#7a51df",
  A: "#5483fa",
  Q: "#f39728",
  M: "#4354ca",
  S: "#18888e",
  W: "#11867c",
  C: "#5169d9",
  H: "#af62cd",
  E: "#c76943",
  U: "#169b92",
  T: "#6356ba",
  B: "#7c64cb",
  F: "#6297ac",
};
const fmt = (n) =>
  n == null
    ? "—"
    : typeof n === "number"
      ? n.toLocaleString("en-US")
      : typeof n === "boolean"
        ? n
          ? "Yes"
          : "No"
        : html(n);
const val = (s, max, f) => pathIndex(s, max + 1, f) || f,
  versions = [...new Set(M.map((m) => m.family))];
const fields = {
  headline_b: "Headline · B parameters",
  basis: "Count convention",
  active_b: "Active · B",
  effective_b: "Effective · B",
  prefill_b: "Prefill · B",
  decode_b: "Decode · B",
  extra_lookup_b: "Lookup bank · B",
  extra_mtp_b: "Prediction bank · B",
  blocks: "Physical blocks",
  width: "Hidden width",
  applications: "Reference applications",
  execution: "Execution basis",
  loop_core: "Reused blocks",
  passes: "Reference passes",
  attention: "Attention",
  q_heads: "Query heads",
  kv_heads: "Base KV heads",
  head_dim: "Base head dimension",
  global_kv_override: "Global KV head override",
  global_dim_override: "Global dimension override",
  attention_k_eq_v: "Global K = V",
  kv_shared_layers: "KV sharing count",
  window: "Sliding window",
  context_limit: "Configured positions",
  latent_rank: "Latent rank",
  linear_key_heads: "Linear key heads",
  linear_value_heads: "Linear value heads",
  indexer_budget: "Indexer budget",
  streams: "Residual streams",
  moe_blocks: "Expert blocks",
  pool: "Routed experts",
  top_k: "Experts selected",
  dense_width: "Dense width",
  expert_width: "Expert width",
  shared_width: "Shared width",
  aux_depth: "Auxiliary depth",
  per_layer_embedding: "Per-layer embedding",
  vocabulary: "Vocabulary",
};
function plain(m, t, r) {
  if (m.context_limit && t > m.context_limit)
    return { reason: "Above configured positions" };
  if (
    /[^GL]/.test(m.pattern) ||
    m.kv_shared_layers ||
    m.loop_core ||
    m.global_dim_override ||
    m.global_kv_override ||
    m.attention_k_eq_v
  )
    return { reason: "Specialized cache required" };
  if (!m.head_dim || !m.kv_heads) return { reason: "Missing geometry" };
  const slots = [...m.pattern].reduce(
    (v, x) => v + (x === "L" && r === "bounded" ? Math.min(t, m.window) : t),
    0,
  );
  return { slots, bytes: 4 * slots * m.head_dim * m.kv_heads };
}
const murl = (a, b, t, r, x, y) => `#compare/${a}/${b}/${t}/${r}/${x}/${y}`;
function chooser(side, idx, act) {
  const initial = M[idx];
  popup(
    "Choose model " + (side ? "B" : "A"),
    `<input id="query" class="field" aria-label="Find a checkpoint" placeholder="Search 53 model profiles…"><div class="chips">${["All", ...versions].map((n) => `<button>${n}</button>`).join("")}</div><div id="matches"></div>`,
  );
  let family = "All";
  function refresh() {
    all(".chips button").forEach((b) => {
      b.classList.toggle("on", b.textContent === family);
      b.onclick = () => {
        family = b.textContent;
        refresh();
      };
    });
    const list = M.filter(
      (m) =>
        (family === "All" || m.family === family) &&
        norm(m.id).includes(norm($("#query").value)),
    ).sort(
      (a, b) =>
        a.year - b.year ||
        (a.release_date || "").localeCompare(b.release_date || ""),
    );
    $("#matches").innerHTML =
      list
        .map(
          (m) =>
            `<button class="result" data-index="${M.indexOf(m)}"><span>${html(name(m))}<small>${m.release_date || m.year} · ${m.blocks} blocks · ${m.family}</small></span>${m === initial ? I("check") : ""}</button>`,
        )
        .join("") ||
      "<p>No matching checkpoint. Try a family name or clear the filter.</p>";
    all("[data-index]").forEach(
      (b) =>
        (b.onclick = () => {
          dialog.close();
          act(+b.dataset.index);
        }),
    );
  }
  $("#query").oninput = refresh;
  refresh();
  $("#query").focus();
}
function compare() {
  let ids = [
      pathIndex(route[1], M.length, 27),
      pathIndex(route[2], M.length, 33),
    ],
    pair = ids.map((j) => M[j]),
    t = val(route[3], 1048576, 8192),
    r = route[4] === "full" ? "full" : "bounded",
    loops = pair.map((m, j) =>
      m.loop_core ? val(route[5 + j], 256, m.passes) : 0,
    );
  const url = () => murl(...ids, t, r, ...loops);
  const diff = Object.fromEntries(
    Object.keys(pair[0])
      .filter((k) => JSON.stringify(pair[0][k]) !== JSON.stringify(pair[1][k]))
      .map((k) => [k, pair.map((m) => m[k])]),
  );
  const block = (m, j) => `<div class="prof">
 <button data-do="selectModel" data-side="${j}" class="choice"><span class="badge">${"AB"[j]}</span><span>${html(name(m))}<small>${m.family} · ${m.release_date || m.year}</small></span>${I("chevron-down")}</button>
 <div class="profileBody"><div class="stats">${[
   [fmt(m.blocks), "Blocks"],
   [fmt(m.width), "Width"],
   [m.headline_b == null ? "—" : fmt(m.headline_b) + "B", m.basis],
 ]
   .map(([v, n]) => `<div>${v}<small>${n}</small></div>`)
   .join("")}</div>
 <div class="strips" aria-label="Layer pattern">${[...m.pattern].map((k, l) => `<span title="Block ${l + 1} · ${legend[k]}" style="background:${colors[k]}"></span>`).join("")}</div>
 <div class="legend">${Object.entries(m.counts)
   .map(
     ([k, v]) =>
       `<span><i style="background:${colors[k]}"></i>${v} ${legend[k]}</span>`,
   )
   .join("")}</div>
 <p>${html(m.note)}</p>
 <div class="refs">${[m.config, m.card, ...m.references].map((s, k) => (s ? `<a href="${html(s)}" target="_blank">${["Config", "Card"][k] || "Ref. " + (k - 1)} ${I("external-link")}</a>` : "")).join("")}<button data-do="raw" data-side="${j}">View data</button></div></div></div>`;
  const rows = Object.keys(fields).filter((k) =>
    pair.some((m) => m[k] != null),
  );
  main.innerHTML = `<div class="wrap page"><div class="top head"><div><span class="micro">Model library · 53 profiles</span><h1>Architecture explorer</h1></div><div class="row"><button data-do="link" class="btn">${I("share-2")} Copy link</button><button data-do="export" class="btn primary">${I("download")} Export JSON</button></div></div>
 <div class="examples">${[
   [27, 33, "Gemma 3 vs 4"],
   [5, 6, "Dense vs experts"],
   [0, 21, "Qwen evolution"],
   [40, 46, "DeepSeek evolution"],
   [47, 48, "Looped layers"],
 ]
   .map(
     ([a, b, n]) =>
       `<a class="${a === ids[0] && b === ids[1] ? "on" : ""}" href="#compare/${a}/${b}">${n}</a>`,
   )
   .join("")}</div>
 <div class="pair">${pair.map(block).join("")}</div>
 ${insight(ids) ? `<div class="take"><strong>What to notice</strong><p>${insight(ids)}</p></div>` : ""}<div class="lab"><div class="top"><h2>Run a scenario</h2><a href="#read/19/14">Read the lesson ${I("book-open")}</a></div>
 <div class="controls"><label>Sequence tokens<input class="field" id="tokens" type="number" min="1" max="1048576" required value="${t}"></label><label>Local retention<select id="retain"><option value="bounded">Bounded</option><option ${r === "full" ? "selected" : ""} value="full">Full</option></select></label>${pair.map((m, j) => (m.loop_core ? `<label>${"AB"[j]} · Passes<input required type="number" class="field" min="1" max="256" id="loop${j}" value="${loops[j]}"></label>` : "")).join("")}</div>
 <div class="pair" id="output" aria-live="polite"></div>
 <details><summary>How the estimate works</summary><p>One sequence in BF16. For each ordinary attention block count one key and one value at two bytes each per KV head coordinate per retained token. Bounded retention caps local tokens at the sliding window. Full retention keeps every token. Specialized mechanisms need a separate calculation. Runtime overhead, weights and throughput are outside this estimate.</p><p>Loop scenarios count the fixed blocks once and the reused blocks once per pass. A scenario is conditional. The table retains the published reference or expectation.</p></details></div>
 <div id="evolution"></div><div class="top compareTitle"><h2>Model details</h2><label><input id="changes" type="checkbox"> Differences only</label></div>
 <p class="note">The table highlights changed fields. A dash marks an unavailable or inapplicable value. A count label can differ from the checkpoint name.</p>
 <div class="overflow"><table><thead><tr><th>Text stack</th>${pair.map((m, j) => `<th>${"AB"[j]} · ${html(name(m))}</th>`).join("")}</tr></thead><tbody>${rows.map((k) => `<tr class="${diff[k] ? "different" : "same"}"><td>${fields[k]}</td>${pair.map((m) => `<td>${fmt(m[k])}</td>`).join("")}</tr>`).join("")}</tbody></table></div><p id="none" hidden>No differences among the displayed fields.</p>
 <div class="sourceNote">Snapshot ${as_of} · <a href="data/models.json" download>All profiles and provenance</a> · <a href="${base}architecture/" target="_blank">Original field guide</a></div></div>`;
  let record;
  const update = () => {
    const bad = all(".controls input").find((e) => !e.validity.valid);
    for (let b of all("[data-do=export],[data-do=link]")) b.disabled = !!bad;
    if (bad) {
      $("#output").innerHTML =
        "<p>Enter whole numbers within range. Tokens 1–1,048,576. Passes 1–256.</p>";
      return;
    }
    t = +$("#tokens").value;
    r = $("#retain").value;
    const results = pair.map((m, j) => {
      if (m.loop_core) loops[j] = +$("#loop" + j).value;
      const applications = m.loop_core
        ? m.blocks - m.loop_core + m.loop_core * loops[j]
        : m.applications;
      return {
        id: m.id,
        applications,
        passes: loops[j] || null,
        kv: plain(m, t, r),
      };
    });
    $("#output").innerHTML = results
      .map(
        ({ applications, kv, passes }, j) =>
          `<div><small>${"AB"[j]} · KV cache, BF16</small><b>${kv.bytes != null ? fmt(kv.bytes / 1048576) + " MiB" : "No estimate"}</b><p>${kv.reason || fmt(kv.slots) + " retained token positions across blocks"}${passes ? " · " + passes + " passes" : ""} · ${fmt(applications)} applications</p></div>`,
      )
      .join("");
    record = {
      schema: "asi-atlas/scenario-1",
      source_commit: sha,
      snapshot: as_of,
      profiles: pair,
      tokens: t,
      retention: r,
      precision: "BF16",
      sequences: 1,
      results,
      differences: diff,
      scope:
        "Analytical KV bytes for ordinary layers only. No speed or quality claim.",
    };
    history.replaceState(null, "", url());
    $("#evolution").innerHTML = evolution(ids, t, r, loops);
    let points = all(".time"),
      k = points.indexOf($(".chosen"));
    $(".times").scrollLeft =
      $(".chosen").offsetLeft - $(".times").clientWidth / 2;
    $("[data-do=previous]").disabled = k === 0;
    $("[data-do=next]").disabled = k === points.length - 1;
    actions.previous = () => points[k - 1]?.click();
    actions.next = () => points[k + 1]?.click();
  };
  actions.export = () => download(record, "asi-comparison");
  actions.raw = (b) => {
    let m = pair[b.dataset.side];
    popup(name(m), `<pre>${html(JSON.stringify(m, null, 2))}</pre>`);
  };
  actions.selectModel = (b) => {
    let j = +b.dataset.side;
    chooser(j, ids[j], (v) => {
      ids[j] = v;
      loops[j] = M[v].passes || 0;
      location.hash = url();
    });
  };
  $(".controls").oninput = update;
  $("#changes").onchange = (e) => {
    $("table").classList.toggle("hideSame", e.target.checked);
    $("#none").hidden = !e.target.checked || rows.some((k) => diff[k]);
  };
  update();
}

const { nodes, groups } = await get("map"),
  hues = ["#315cf2", "#9853d3", "#009495", "#ce7624", "#ce4f83"];
const hue = (n) => hues[groups.indexOf(n.group)];
let zoom = 1,
  near = false;
function mapView() {
  let id = pathIndex(route[1] - 1, 26) + 1,
    n = nodes[id - 1],
    edges = [],
    links = nodes.filter(
      (m) => m.links.includes(n.id) || n.links.includes(m.id),
    );
  const drawLink = (a, b) => {
    const x = (a.x + b.x) / 2 + (b.y - a.y) * 0.1,
      y = (a.y + b.y) / 2 - (b.x - a.x) * 0.1,
      active = a.id === id || b.id === id;
    return `<path d="M${a.x} ${a.y} Q${x} ${y} ${b.x} ${b.y}" fill="none" stroke="${active ? hue(n) : "var(--muted)"}" stroke-width="${active ? 2.6 : 1.2}" opacity="${active ? 0.84 : near ? 0 : 0.22}"/>`;
  };
  nodes.forEach((a) =>
    a.links.forEach((k) => {
      const b = nodes[k - 1];
      if (a.id < k || !b.links.includes(a.id)) edges.push([a, b]);
    }),
  );
  const node = (m) => {
    const selected = id === m.id,
      dim = near && !selected && !links.includes(m),
      c = hue(m),
      size = selected ? 18 : Math.min(7 + m.links.length * 1.3, 15);
    return `<a href="#map/${m.id}" aria-label="${m.label}" transform="translate(${m.x} ${m.y})" opacity="${dim ? 0.18 : 1}"><circle r="${size + 10}" fill="${c}" opacity=".12"/><circle r="${size + 5}" fill="var(--paper)" stroke="${c}" stroke-width="${selected ? 2 : 1}"/><circle r="${size}" fill="${c}"/><circle r="3" fill="white"/><text y="${size + 27}" text-anchor="middle">${m.label}</text></a>`;
  };
  main.innerHTML = `<div class="wrap page map"><div class="top head"><div><span class="micro">Reader connections · 26 concepts</span><h1>Intelligence map</h1></div><div class="row"><button data-do="directory" class="btn">${I("list")} All concepts</button><button class="btn" data-do="focus" aria-pressed="${near}">${I("scan")} ${near ? "Show all" : "Focus links"}</button></div></div>
 <div class="mapLayout"><div class="canvas"><div class="legend">${groups.map((g, i) => `<span><i style="background:${hues[i]}"></i>${g}</span>`).join("")}</div>
 <div class="viewport"><svg viewBox="0 0 1020 740" class="graph" aria-label="Reader links" role="group">${edges.map((e) => drawLink(...e)).join("")}${nodes.map(node).join("")}</svg></div>
 <div class="top zoom"><span>${edges.length} reading connections</span><div class="actions">${button("out", "minus", "Zoom out")}${button("reset", "rotate-ccw", "Reset zoom")}${button("in", "plus", "Zoom in")}</div></div></div>
 <aside class="nodeDetail" style="--group:${hue(n)}"><div class="tag"><i></i>${n.group}</div><h2>${n.label}</h2><p>${n.question}</p><a class="btn primary" href="#read/${id}">${I("book-open")} Read unit ${pad(id)}</a>${id === 19 ? '<a href="#compare" class="btn">Explore models</a>' : ""}<h3>Linked units</h3>${links.map((m) => `<a href="#map/${m.id}" class="result"><i style="background:${hue(m)}"></i><span>${m.label}<small>${n.links.includes(m.id) ? (m.links.includes(id) ? "Both directions" : "Linked from this unit") : "Links to this unit"}</small></span>${I("chevron-right")}</a>`).join("")}</aside></div>
 <p class="sourceNote">Lines follow links in the Reader, including reading order. Groups and questions suggest paths to explore. A link alone establishes no dependency. <a href="data/map.json" download>Download map JSON</a></p></div>`;
  function scale(v) {
    zoom = Math.min(2.5, Math.max(1, v));
    const g = $(".graph"),
      c = $(".viewport");
    g.style.width = 100 * zoom + "%";
    c.scrollLeft = (g.clientWidth * n.x) / 1020 - c.clientWidth / 2;
    c.scrollTop = (g.clientHeight * n.y) / 740 - c.clientHeight / 2;
  }
  scale(zoom);
  Object.assign(actions, {
    in: () => scale(zoom + 0.35),
    out: () => scale(zoom - 0.35),
    reset: () => scale(1),
    focus: () => {
      near = !near;
      mapView();
    },
    directory: () =>
      popup(
        "All concepts",
        nodes
          .map(
            (m) =>
              `<a class="result" href="#map/${m.id}"><i style="background:${hue(m)}"></i><span>${m.label}<small>${html(m.unit)}</small></span></a>`,
          )
          .join(""),
      ),
  });
}
const library = [
  ...nodes.map((n) => [n.label, "Concept · " + n.group, "#map/" + n.id]),
  ...M.map((m, j) => [
    name(m),
    m.family + " · " + m.blocks + " blocks",
    "#compare/" + j + "/" + (j === 33 ? 27 : 33),
  ]),
  ...units.map((u) => [u.title, "Reader · Unit " + pad(u.id), "#read/" + u.id]),
  ...units.flatMap((u) =>
    u.sections.map((s, j) => [
      s.heading,
      "Unit " + pad(u.id) + " · " + u.title,
      "#read/" + u.id + "/" + j,
    ]),
  ),
  ...technical.records.map((x) => [
    x.title,
    "Technical edition · Public source",
    x.url,
  ]),
];
actions.search = () => {
  popup(
    "Search the guide",
    `<input class="field" id="query" placeholder="Models, concepts and chapter headings" aria-label="Search query"><div id="matches"></div>`,
  );
  let q = $("#query");
  function refresh() {
    const s = q.value.trim().toLowerCase(),
      words = s.match(/[a-z0-9]+/g) || [];
    let arr = s
      ? library
          .map(([t, d, url]) => {
            const target = norm(t),
              v = norm(s),
              score = !v
                ? 0
                : target === v
                  ? 10
                  : target.startsWith(v)
                    ? 8
                    : target.includes(v)
                      ? 6
                      : words.every((w) => target.includes(w))
                        ? 4
                        : words.every((w) => norm(t + d).includes(w))
                          ? 1
                          : 0;
            return [t, d, url, score];
          })
          .filter((x) => x[3])
          .sort((a, b) => b[3] - a[3])
      : [
          ["Explore model families", "Architecture explorer", "#compare"],
          ["Browse connections", "Intelligence map", "#map"],
          ["Start reading", "Unit 01", "#read/1"],
        ];
    $("#matches").innerHTML = arr.length
      ? arr
          .map(
            ([title, d, url]) =>
              `<a class="result" href="${html(url)}" ${url.startsWith("https:") ? 'target="_blank"' : ""}>${I(url.startsWith("#map") ? "waypoints" : url.startsWith("#compare") ? "layers" : url.startsWith("https:") ? "external-link" : "book-open")}<span>${html(title)}<small>${html(d)}</small></span></a>`,
          )
          .join("")
      : "<p>No match. Try “memory”, “Qwen 4” or a shorter heading.</p>";
    $("#matches").scrollTop = 0;
  }
  refresh();
  q.oninput = refresh;
  q.onkeydown = (e) => {
    if (e.key === "Enter") $("#matches a")?.click();
  };
  q.focus();
};
window.onhashchange = render;
render();

function evolution(ids, t, r, loops) {
  const m = M[ids[1]],
    timeline = M.filter((x) => x.family === m.family).sort(
      (a, b) =>
        a.year - b.year ||
        (a.release_date || "").localeCompare(b.release_date || ""),
    ),
    j = timeline.indexOf(m),
    limit = Math.max(...timeline.map((x) => x.blocks));
  return `<div class="evolve"><div class="top"><h3>${m.family} · Block depth over time</h3><small>Choose B, keep A fixed</small></div>
 <div class="times">${timeline.map((v, i) => `<a class="time ${i === j ? "chosen" : ""}" aria-label="Compare against ${html(name(v))}" title="${html(name(v))} · ${v.release_date || v.year}" href="${murl(ids[0], M.indexOf(v), t, r, loops[0], v.passes || 0)}"><small>${v.blocks}</small><i style="height:${Math.max(3, Math.round((v.blocks * 60) / limit))}px"></i><small>${i === 0 || timeline[i - 1].year !== v.year ? v.year : "·"}</small></a>`).join("")}</div><div class="top"><div class="row">${button("previous", "chevron-left", "Previous model")}<strong>${name(m)}</strong>${button("next", "chevron-right", "Next model")}</div><small>${j + 1} of ${timeline.length}</small></div><p>Each bar counts physical blocks. Dates follow the source records. Order within a year is approximate where only the year is known.</p></div>`;
}
function insight(ids) {
  const key = ids.join(",");
  return (
    {
      "27,33":
        "Both diagrams show 40 local and eight global layers. Look inside a global layer. Gemma 4 specifies one 512-dimensional KV head and ties keys to values. Its configured position limit doubles to 262,144. The identical strips hide a change in memory geometry.",
      "5,6":
        "Qwen2 adds a bank of experts while keeping 28 blocks and four KV heads. Try 4,096 tokens. Both ordinary caches use 224 MiB, even though the mixture stores nearly 50 billion more feed-forward matrix entries.",
      "47,48":
        "A physical layer can run many times. Set Huginn to eight passes. Its four shared blocks run 32 times in total, with two blocks on either side bringing the total to 36 applications.",
      "0,21":
        "Read from left to right. The original Qwen uses global attention throughout. Qwen4 interleaves Gated DeltaNet blocks with ten sparse attention slots. The 35B label and the number of parameters activated per token answer different questions.",
      "40,46":
        "Look at the attention schedule. The distribution of local and compressed attention changes the storage assumptions. Compare the phase-specific parameter counts before drawing a conclusion about cost.",
    }[key] || ""
  );
}
