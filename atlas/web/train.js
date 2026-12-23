(() => {
  "use strict";
  const byId = id => document.getElementById(id);
  const template = JSON.parse(byId("trip-source").textContent);
  const citation = template.citation;
  if (document.querySelector('[name="book-revision"]').content !== citation.edition) return;
  const form = byId("predict"), input = byId("label"), output = byId("outcomes");
  const message = byId("trip-message"), copyBox = byId("manual-copy");
  const link = new URL(asiMount+citation.url, location.origin);
  const cite = 'Corben Sorenson, The ASI Stack, “' + citation.title + '”. Book ' +
    citation.edition + '. ' + link + ' · Section SHA-256 ' + citation.section;
  let day, result;
  function service(number) {
    const canceled = day === 'Thursday' ? 17 : number;
    const notices = [[17,"Wednesday","B","Running"],
      [number, day, "B", canceled === number ? "Canceled" : "Running"],
      [17, day, "C", canceled === 17 ? "Canceled" : "Running"]];
    const decide = id => id === canceled ? "Rebook" : "Keep";
    return {notices, decisions:[decide(17),decide(Math.min(17,number))]};
  }
  function clear() {
    input.setCustomValidity("");
    result = null;
    output.hidden = true;
    copyBox.hidden = true;
    byId("save-ticket").disabled = false;
    message.textContent = "";
    byId("other").textContent = "42";
  }
  function setup(which = "Thursday", number = 8) {
    day = which;
    form.reset();
    input.value = number;
    byId("worked").open = false;
    byId("premise").textContent = day === "Thursday"
      ? "Two clerks agree that a passenger on train 17 needs a new ticket. What happens if we change the number of a different train?"
      : "This time train 17 ran and train 42 was canceled. Both clerks say keep the ticket. Will the same change still matter?";
    byId("ticket-day").textContent = day + " · Train 17";
    document.querySelectorAll(".today").forEach(e => e.textContent = day);
    const {notices} = service(42);
    byId("other-status").textContent = notices[1][3];
    byId("booked-status").textContent = notices[2][3];
    byId("next-day").textContent = day === "Thursday" ? "Try Friday’s case" : "Back to Thursday";
    clear();
  }
  function start() {
    const params = new URLSearchParams(location.search);
    const requested=params.get("day"), value=params.get("label");
    if (!requested && !value) return setup();
    if (["Thursday","Friday"].includes(requested) && /^[1-9]\d{0,2}$/.test(value) &&
        ![17,42].includes(+value) && params.get("edition")===citation.edition) {
      setup(requested, +value);
    } else {
      setup();
      message.textContent = "This link is incomplete or uses a different edition. Showing the original puzzle.";
    }
  }
  const go = (next) => {
    history.replaceState(null,"",location.pathname);
    setup(next);
    byId("ticket-day").scrollIntoView({block:"center"});
    input.focus({preventScroll:true});
  };
  form.hidden = false;
  byId("cite-ticket").hidden = false;
  start();
  form.oninput = clear;
  form.querySelector('[type="reset"]').onclick = e => { e.preventDefault(); go("Thursday"); };
  form.onsubmit = e => {
    e.preventDefault();
    const label = input.valueAsNumber;
    if (!Number.isInteger(label) || label<1 || label>999 || label===17 || label===42) {
      input.setCustomValidity("Use a different train number from 1 to 999. Train 17 is booked and 42 is the original.");
      input.reportValidity();
      return;
    }
    const prediction = form.elements.guess.value;
    const original = service(42), changed = service(label);
    result = {...template, day, label, prediction, booking:[17,day,"B"], flexible:true,
      notices:original.notices, changed:changed.notices, before:original.decisions, after:changed.decisions};
    const [a,b] = result.after;
    const correct = prediction === (a===b?"same":"different");
    byId("result-title").textContent = a===b?"The clerks still agree.":"The clerks disagree.";
    byId("verdict").textContent = (correct?"You predicted this. ":"Your prediction missed this change. ")+
      "Train 42 is now "+label+". The passenger still holds "+day+"’s 17.";
    byId("other").textContent = "42 → " + label;
    const table = byId("decisions");
    table.replaceChildren();
    ["A · Train and day","B · Lowest number"].forEach((name,i)=>{
      const row = table.insertRow();
      const th = document.createElement("th");
      th.scope = "row"; th.textContent = name; row.append(th);
      row.insertCell().textContent = result.before[i];
      const answer = row.insertCell();
      answer.textContent = result.after[i] + (i && a!==b?" · Wrong ticket":"");
      if (i && a!==b) answer.className="miss";
    });
    byId("why").textContent = "Clerk A checks the ticket number and day, even when the platform changes. "+
      (a===b ? "Clerk B still picks 17 because it is smaller than "+label+". Try a number below 17 to separate the rules."
      : "Clerk B follows train "+label+" because its number is smaller. "+
        (a==="Rebook" ? "That leaves the passenger stranded with a canceled ticket." : "That rebooks a passenger whose train ran."));
    output.hidden=false;
    byId("result-title").focus({preventScroll:true});
    output.scrollIntoView({block:"start"});
  };
  byId("again").onclick=()=>{input.focus();input.select()};
  byId("next-day").onclick=()=>go(day==="Thursday"?"Friday":"Thursday");
  async function copy(text, status) {
    try {
      await navigator.clipboard.writeText(text);
      status.textContent="Copied.";
    } catch {
      copyBox.hidden=false;copyBox.value=text;copyBox.focus();copyBox.select();
      status.textContent="Clipboard unavailable. Copy the selected text.";
    }
  }
  byId("cite-ticket").onclick=()=>copy(cite,byId("cite-status"));
  byId("copy-run").onclick=()=>{
    const url = new URL(location.pathname,location.origin);
    url.search = new URLSearchParams({day,label:result.label,edition:citation.edition});
    copy(url.href,message);
  };
  byId("export-run").onclick=()=>{
    const a=document.createElement("a");
    a.href=URL.createObjectURL(new Blob([JSON.stringify(result,null,2)],{type:"application/json"}));
    a.download="ticket.json";a.click();
    setTimeout(()=>URL.revokeObjectURL(a.href),1000);
  };
  byId("save-ticket").onclick=async e=>{
    const button=e.currentTarget, current=result;
    button.disabled=true;
    try {
      const store=researchStore();
      const original={id:citation.id,source:citation.url,claim:citation.title,
        finding:"Booking investigation · "+current.day+" · 42 to "+current.label,limit:template.scope};
      const fields=["What happens if only train 42 changes to "+current.label+" on "+current.day+"?",
        "The clerks give "+(current.prediction==="same"?"the same answer.":"different answers."),cite,
        "A and B before: "+current.before.join(", ")+". After: "+current.after.join(", ")+".",
        "The lower number can coincide with the booked train.","Reverse which train ran.",template.scope,""];
      const data={uid:crypto.randomUUID(),version:1,revision:citation.edition,original,fields,scenario:null,citation:await citations.resolve("#"+encodeURIComponent(JSON.stringify([citation.edition,document.querySelector('[name="atlas-build"]').content,citation.id])))};
      await store.mutate(null,await store.seal(data));
      if(current===result)message.textContent="Saved to your notebook on this device.";
    } catch {
      button.disabled=false;
      message.textContent="Could not save on this device. Download the result to keep a copy.";
    }
  };
})();
