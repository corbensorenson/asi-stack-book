"use strict";

// This adapter runs with Quarto's pinned Fuse.js and autocomplete renderer.
let asiBookSearch;
let asiBookSearchRequest;
let asiEvidenceRequest;
let asiNativeReady = false;
const asiScopes = [
  ["", "All"],
  ["evidence", "Research evidence"],
  ["reading", "Reading"],
  ["history", "History"],
];

function asiCurrentScope(state) {
  if (typeof state.context.asiScope === "string") return state.context.asiScope;
  try {
    const saved = sessionStorage.getItem("asi-book-search-scope");
    return asiScopes.some(([value]) => value === saved) ? saved : "";
  } catch {
    return "";
  }
}

function asiSearchScopes(createElement, state, setContext, refresh) {
  const scope = asiCurrentScope(state);
  const select = createElement("select", {
    value: scope,
    "aria-label": "Search scope",
    onChange(event) {
      const selected = event.currentTarget.value;
      try { sessionStorage.setItem("asi-book-search-scope", selected); } catch { /* Storage is optional. */ }
      setContext({ ...state.context, asiScope: selected, expanded: [] });
      refresh();
    },
  }, asiScopes.map(([value, label]) => createElement("option", {value}, label)));
  const label = createElement("label", {class: "asi-search-scope"}, ["Search scope ", select]);
  if (state.query && state.collections.every(collection => !collection.items.length)) {
    return createElement("div", {}, [label,
      createElement("p", {}, "Try a shorter phrase, a paper name, or an exact evidence ID.")]);
  }
  return label;
}

function asiSetSearchRows(rows) {
  const research = new Map(rows.filter(row => row.evidence && row.evidence_primary)
    .map(row => [row.evidence.id, row]));
  const evidence = asiEvidenceSearch.index([...research.values()].map(row => row.evidence));
  const identifiers = new Map();
  for (const row of rows) {
    for (const key of row.identifier_keys || []) {
      if (!identifiers.has(key)) identifiers.set(key, []);
      identifiers.get(key).push(row);
    }
  }
  const native = rows.filter(row => !row.evidence && !row.identifier_keys);
  const scopes = new Map();
  asiBookSearch = {research, evidence, native, scopes, identifiers};
}

function asiLoadFullIndex() {
  if (!asiBookSearchRequest) {
    asiBookSearchRequest = fetch(offsetURL("search.json")).then(response => {
      if (!response.ok) throw new Error("Could not load the book search index");
      return response.json();
    }).then(rows => { asiSetSearchRows(rows); asiNativeReady = true; }).catch(error => {
      asiBookSearchRequest = undefined;
      throw error;
    });
  }
  return asiBookSearchRequest;
}

function asiIdentifierKeys(query) {
  const match = /^\s*(?:scifact(?:-open)?\s+)?(?:(claim|case|paper|document)\s*)?(?:(?:number|id)\s*)?[:#]?\s*(\d+)\s*$/i.exec(query);
  if (!match) return [];
  const kind = (match[1] || "").toLowerCase();
  const id = match[2];
  if (kind === "claim" || kind === "case") return ["claim:"+id];
  if (kind === "paper" || kind === "document") return ["paper:"+id];
  return ["claim:"+id, "paper:"+id];
}

const asiCaseShards = new Map();

function asiCaseKeys(query) {
  const numeric = asiIdentifierKeys(query);
  if (numeric.length) return numeric;
  const key = query.trim().toLowerCase();
  if (/^evidence_case:[a-z0-9_-]+$/.test(key) ||
      /^[a-z0-9]+(?:[-_][a-z0-9]+){2,}$/.test(key) ||
      /^[a-z][a-z0-9]*[-_]\d+$/.test(key)) {
    return [key];
  }
  return [];
}

async function asiCaseRows(query) {
  return (await Promise.all(asiCaseKeys(query).map(async (key) => {
    let bucket = 0;
    for (const char of key) bucket = (31 * bucket + char.charCodeAt(0)) % 32;
    if (!asiCaseShards.has(bucket)) {
      const filename = String(bucket).padStart(2, "0") + ".json";
      asiCaseShards.set(bucket, fetch(offsetURL("case-lookup/" + filename))
        .then((response) => {
          if (!response.ok) throw new Error("Exact case lookup unavailable");
          return response.json();
        })
        .catch((error) => { asiCaseShards.delete(bucket); throw error; }));
    }
    return (await asiCaseShards.get(bucket))[key] || [];
  }))).flat();
}

async function asiLookup(query, scope, options) {
  if (!asiNativeReady && (scope === "reading" || scope === "history")) await asiLoadFullIndex();
  if (!asiBookSearch) {
    if (!asiEvidenceRequest) {
      asiEvidenceRequest = fetch(offsetURL("evidence-search.json")).then(response => {
        if (!response.ok) throw new Error("Evidence index unavailable");
        return response.json();
      }).then(rows => { if (!asiNativeReady) asiSetSearchRows(rows); }).catch(() => {
        asiEvidenceRequest = undefined;
        return asiLoadFullIndex();
      });
    }
    await asiEvidenceRequest;
  }
  const caseRows = scope === "reading" || scope === "history"
    ? [] : await asiCaseRows(query).catch(async () => { await asiLoadFullIndex(); return []; });
  const first = asiSearchResults(query, scope, options, caseRows);
  if (first.length || asiNativeReady) return first;
  // A miss can still be a chapter phrase or an unfeatured case.
  await asiLoadFullIndex();
  return asiSearchResults(query, scope, options, caseRows);
}

function asiSearchResults(query, scope, options, caseRows = []) {
  const {research, evidence, native, scopes} = asiBookSearch;
  let evidenceRows = [];
  if (!scope || scope === "evidence") {
    const floor = query.trim().split(/\s+/).length >= 7 ? 450 : 570;
    const ranked = evidence(query);
    evidenceRows = (scope ? ranked : ranked.filter(hit => hit.score >= floor).slice(0, 3))
      .map(hit => ({...research.get(hit.record.id), match: hit.reason, score:hit.score}));
  }
  let bookRows = [];
  if (scope !== "evidence") {
    if (!scopes.has(scope)) {
      const collection = native.filter(row => !scope || row.asi_scope === scope);
      scopes.set(scope, new window.Fuse(collection, kFuseIndexOptions));
    }
    bookRows = scopes.get(scope).search(query, {...options, limit: options.limit * 2}).map(hit => hit.item);
    if (!scope) {
      bookRows = [...bookRows.filter(row => row.asi_scope !== "history"),
        ...bookRows.filter(row => row.asi_scope === "history")];
    }
  }
  const escape = value => value.replace(/[&<>"']/g, character => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  })[character]);
  if (!scope || scope === "evidence") {
    const exact = new Map();
    const curated = new Map(evidenceRows.map(row => [row.href, row]));
    for (const key of asiIdentifierKeys(query)) {
      for (const row of asiBookSearch.identifiers.get(key) || []) {
        exact.set(row.href, curated.get(row.href) || row);
      }
    }
    for (const row of caseRows) exact.set(row.href, curated.get(row.href) || row);
    evidenceRows = [...exact.values(), ...evidenceRows.filter(row => !exact.has(row.href))];
  }
  if (!scope || scope === "reading") {
    const name = query.trim().toLocaleLowerCase().replace(/^(?:define|definition of|what is (?:an? )?)\s*/,"").replace(/\?$/,"");
    const definitions = asiBookSearch.identifiers.get("term:" + name) || [];
    if (definitions.length) {
      // An exact definition beats a loose mention; preserve curated worked examples.
      const preferred = evidenceRows.filter(row => row.score === undefined || row.score >= 800);
      evidenceRows = [...preferred, ...definitions, ...evidenceRows.filter(row => !preferred.includes(row))];
    }
  }
  const evidenceRoutes = new Set(evidenceRows.map(row => row.href));
  return [...evidenceRows, ...bookRows.filter(row => !evidenceRoutes.has(row.href))].slice(0, options.limit).map(row => {
    const fragmentAt = row.href.indexOf("#");
    const fragment = fragmentAt < 0 ? "" : row.href.slice(fragmentAt);
    const base = fragmentAt < 0 ? row.href : row.href.slice(0, fragmentAt);
    const queryAt = base.indexOf("?");
    const params = new URLSearchParams(queryAt < 0 ? "" : base.slice(queryAt + 1));
    params.set(kQueryArg, query);
    const href = (queryAt < 0 ? base : base.slice(0, queryAt)) + "?" + params.toString() + fragment;
    const text = row.evidence
      ? '<span class="asi-evidence-result">' + escape(row.evidence.summary || "") + '</span>' +
        '<span class="asi-evidence-limit"><strong>Scope</strong> ' + escape(row.evidence.limit || "") + '</span>' +
        (row.evidence.outside_question ? '<span class="asi-evidence-limit"><strong>Outside this result</strong> ' + escape(row.evidence.outside_question) + '</span>' : '') +
        '<span class="asi-evidence-limit">' + escape(row.match) + '</span>'
      : highlightMatch(query, row.text);
    const section = [row.evidence_kind || row.section, row.evidence?.measurement].filter(Boolean).join(" · ");
    return {title: row.title, section, href, text, crumbs: row.crumbs, evidenceId: row.evidence_id};
  });
}
