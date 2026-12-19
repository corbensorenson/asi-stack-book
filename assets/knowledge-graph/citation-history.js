"use strict";

// Use the authored records at each revision. Their dispositions are plain text;
// the rendered study summaries can also contain metrics computed from a pinned run.
function describeCitation(id, passages, studies) {
  const [kind, key] = id.split(":");
  if (kind === "evidence_passage") {
    const p = passages.find(row => row.id === key);
    if (!p) return null;
    const successor = passages.find(row => row.links.some(link => link.predicate === "supersedes_decision" && link.target === id));
    return {id, decision:p.disposition || p.summary, scope:p.limit, detail:p.summary, title:p.title, url:p.url,
      method:p.method, measurement:p.measurement, unmeasured:p.unmeasured, version:p.record_version, question:p.question,
      links:p.links.map(link => [link.predicate, link.target]), sourceSection:p.source_section,
      locators:p.locators?.map(link => [link.label, link.url]), aliases:p.aliases, outside:p.outside_question, successor:successor?.id,
      source:"products/evidence_passages.json"};
  }
  const study = kind === "study" && studies.studies.find(row => row.id === key);
  const run = studies.runs.find(row => row.id === (kind === "study" ? study?.featured_run : key));
  if (!run) return null;
  return {id, title:kind === "study" ? study.title : run.title, decision:run.disposition, scope:run.limit,
    detail:run.method, summaryTemplate:run.result_summary, digest:run.result_sha256, protocol:run.protocol_sha256, run:run.id, source:run.result,
    followups:studies.runs.filter(row => row.follow_up_to === run.id).map(row => row.id).sort(),
    study:run.study, studyQuestion:study?.question, claim:study?.claim, parent:run.follow_up_to,
    sourceRevision:run.source_commit, protocolFile:run.protocol, format:run.format,
    question:run.question, unmeasured:run.unmeasured, command:run.command,
    inputs:[...(run.inputs || [])].sort(), pins:run.input_blobs, review:run.replay_review,
    aliases:run.aliases, outside:run.outside_question,
    url:"products/evidence-registry/study-" + run.study + ".html#run-" + run.id};
}

// A saved observation and permission to rely on it in a new setting are separate questions.
const conditions = {
  consumer: "Consumer or decision changed. Check which record the new consumer actually reads and repeat its decision on matched cases.",
  model: "Model changed. Identify both versions and repeat the comparison with the new version and the original scoring rule.",
  source: "Source or data changed. Locate the revised passage or dataset and check the claim against that version.",
  policy: "Policy changed. Record the old and new rules and reassess the affected cases under the new rule.",
  environment: "Environment changed. Record both configurations and repeat the measurement on the target system.",
  observer: "Observer or evaluator changed. Check shared inputs and repeat the judgment with the intended observer.",
  unknown: "Conditions unknown. Identify the intended consumer, inputs, rule and setting before drawing a conclusion."
};

const dependencies = {
  decision:"Decision", scope:"Limit", detail:"Method or summary", digest:"Result digest", protocol:"Protocol digest",
  method:"Method", measurement:"Measurement", unmeasured:"Unmeasured outcomes", version:"Record version",
  summaryTemplate:"Reported result", question:"Question", studyQuestion:"Study question", claim:"Study claim",
  run:"Run", study:"Study", parent:"Predecessor", format:"Measurement format", source:"Result or record file",
  sourceRevision:"Source revision", command:"Replay command", protocolFile:"Protocol file", inputs:"Input files",
  sourceSection:"Source section", locators:"Source locations", links:"Evidence relationships",
  url:"Cited destination", successor:"Governing correction", review:"Replay substitution"
};

function differences(before, after) {
  if (!before || !after) return [];
  const changes = [];
  function check(label, a, b) {
    if (JSON.stringify(a) !== JSON.stringify(b)) changes.push({label, before:a, after:b});
  }
  for (const [key, label] of Object.entries(dependencies)) check(label, before[key], after[key]);
  const files = new Set([...Object.keys(before.pins || {}), ...Object.keys(after.pins || {})]);
  for (const path of files) check("Input " + path, before.pins?.[path], after.pins?.[path]);
  return changes;
}

function useDecision(change, setting) {
  const reasons = [];
  if (!change.before || !change.after) reasons.push("Find the missing record or its replacement at the cited revision.");
  if (change.successor) reasons.push("Use the governing correction below and check which parts of the earlier decision it replaces.");
  if (change.changes.length) reasons.push("Review each difference below. Recheck affected claims against the current evidence and repeat measurements that depend on changed inputs.");
  if (setting) reasons.push(conditions[setting] || conditions.unknown);
  return {
    status: reasons.length ? "Hold this inference" : "Keep the recorded scope",
    reasons: reasons.length ? reasons : ["The compared fields agree. Check the original limits and any later runs before reuse. This comparison cannot establish performance in a new setting."]
  };
}

function displayUse(output, change, setting) {
  const add = (tag, text, parent = output) => {
    const item = document.createElement(tag);
    item.textContent = text;
    parent.append(item);
    return item;
  };
  const decision = useDecision(change, setting);
  add("h3", decision.status).dataset.applicability = "true";
  for (const reason of decision.reasons) add("p", reason);
  if (change.changes.length) {
    const details = add("details", "");
    add("summary", "Inspect changed fields (" + change.changes.length + ")", details);
    const list = add("dl", "", details);
    const value = v => v == null ? "unrecorded" : typeof v === "string" ? v : JSON.stringify(v);
    for (const field of change.changes) {
      add("dt", field.label, list);
      add("dd", "Saved · " + value(field.before), list);
      add("dd", "Current · " + value(field.after), list);
    }
    list.style.overflowWrap = "anywhere";
  }
  if (change.after?.review) add("p", "Replay input · " + change.after.review.path + ". " + change.after.review.scope);
}

function compareCitation(id, prior, current) {
  const before = describeCitation(id, prior.passages, prior.studies);
  const after = describeCitation(id, current.passages, current.studies);
  const result = {before, after, changes:differences(before, after)};
  if (!before) return {...result, meaning:"Record absent from saved revision"};
  if (!after) return {...result, meaning:"Record absent from current revision"};
  if (after.successor) {
    const successor = describeCitation("evidence_passage:" + after.successor, current.passages, current.studies);
    return {...result, successor, meaning:before.successor === after.successor
      ? "Correction already recorded at the saved revision" : "A correction superseded the saved decision"};
  }
  if (after.run !== before.run) {
    // A change in which run is featured alone does not prove a correction or a follow-up.
    const seen = new Set();
    let predecessor = after.run;
    while (predecessor && !seen.has(predecessor)) {
      seen.add(predecessor);
      predecessor = current.studies.runs.find(row => row.id === predecessor)?.follow_up_to;
      if (predecessor === before.run) return {...result, meaning:"Follow-up under different or additional conditions"};
    }
    return {...result, meaning:"Featured comparison changed; inspect both studies"};
  }
  const substantive = ["decision","scope","detail","digest","protocol","method","measurement","unmeasured","version","summaryTemplate"];
  if (substantive.some(key => JSON.stringify(before[key]) !== JSON.stringify(after[key]))) {
    return {...result, meaning:"Evidence or claim text changed; inspect the two versions"};
  }
  const added = (after.followups || []).filter(key => !before.followups.includes(key));
  if (added.length) return {...result, followups:added.map(key =>
    describeCitation("study_run:" + key, current.passages, current.studies)),
    meaning:"A later run followed up the saved result"};
  if (JSON.stringify(after.links) !== JSON.stringify(before.links)) {
    return {...result, meaning:"Evidence relationships changed; inspect the linked records"};
  }
  if (result.changes.length) return {...result, meaning:"Check the changed evidence dependencies"};
  const same = JSON.stringify({...before, pins:null}) === JSON.stringify({...after, pins:null});
  return {...result, meaning:same ? "Same recorded decision and presentation" : "Editorial or navigation change; decision and evidence fields match"};
}

if (typeof module !== "undefined") module.exports = {compareCitation, useDecision};

if (typeof document !== "undefined") {
  const form = document.getElementById("history-form");
  const output = document.getElementById("history-output");
  const root = "https://github.com/corbensorenson/asi-stack-book/blob/";
  const initial = new URLSearchParams(location.search);
  const get = async url => {
    const response = await fetch(url);
    if (!response.ok) throw new Error("Could not read revision evidence (" + response.status + ").");
    return response.json();
  };
  let generation = 0;
  async function show() {
    const request = ++generation;
    const id = form.elements.record.value.trim(), revision = form.elements.revision.value.trim().toLowerCase();
    output.textContent = "Loading revision…";
    try {
      if (!/^(study|study_run|evidence_passage):[a-z0-9-]+$/.test(id) || !/^[a-f0-9]{40}$/.test(revision))
        throw new Error("Enter a passage, study or run ID and a full 40-character book revision.");
      const current = await get("citation-current.json");
      let prior = current;
      if (current.revision !== revision) {
        if (current.archived.includes(revision)) prior = await get("saved-revisions/" + revision + ".json");
        else {
          const relation = await get("https://api.github.com/repos/corbensorenson/asi-stack-book/compare/" + revision + "..." + current.revision);
          if (!["ahead", "identical"].includes(relation.status)) throw new Error("The saved revision is outside this book revision’s ancestry.");
          const base = "https://raw.githubusercontent.com/corbensorenson/asi-stack-book/" + revision + "/products/";
          prior = id.startsWith("evidence_passage:") ? {passages:await get(base + "evidence_passages.json")} : {studies:await get(base + "research_studies.json")};
        }
      }
      if (request !== generation) return;
      const change = compareCitation(id, prior, current);
      output.replaceChildren();
      const heading = document.createElement("h2"); heading.textContent = change.meaning; output.append(heading);
      displayUse(output, change, form.elements.setting.value);
      for (const [label, row, sha] of [["Saved record", change.before, revision], ["Current record", change.after, current.revision], ["Governing correction", change.successor, current.revision], ...(change.followups || []).map(row => ["Later run", row, current.revision])]) {
        if (!row) continue;
        const h = document.createElement("h3"); h.textContent = label + " · " + row.title; output.append(h);
        for (const value of [row.decision, row.scope, row.detail === row.decision ? null : row.detail, sha]) {
          if (value) {
            const p = document.createElement("p");
            const prose = value.replace("The {pairs} matched cells", "The matched cells");
            p.textContent = /\{[^}]+\}/.test(prose) ? "The revision-pinned source gives the values for this field." : prose;
            output.append(p);
          }
        }
        const link = document.createElement("a"); link.href = root + sha + "/" + row.source; link.textContent = "Revision-pinned source"; output.append(link);
        if (label !== "Saved record") {
          const live = document.createElement("a"); live.href = "../../" + row.url; live.textContent = "Open the cited passage"; output.append(" · ",live);
        }
      }
      const url = new URL(location.href); url.search = new URLSearchParams({record:id,revision}).toString(); history.replaceState(null,"",url);
    } catch (error) { if (generation === request) output.textContent = error.message; }
  }
  form.elements.record.value = initial.get("record") || "study:crossed-receiver";
  form.elements.revision.value = initial.get("revision") || form.elements.revision.defaultValue;
  form.addEventListener("input", () => {
    generation++;
    output.textContent = "Compare revisions to check these choices.";
  });
  form.addEventListener("submit", event => {event.preventDefault(); show();});
  if (initial.has("record") && initial.has("revision")) show();
}
