```{=html}
<style>
.infer-demo{--lab-ink:#12625e;--lab-pale:#e4f5ef;background:#f7faf9;color:#162f40;border:1px solid #a4c6c2;border-radius:.7rem;padding:clamp(.75rem,3vw,1.4rem);margin:1rem 0 1.5rem;line-height:1.4;font-size:.94rem}
.infer-demo h4{font-size:1.18rem;color:#0d474b;margin:0 0 .3rem;padding:0}
.infer-demo .caption{font-size:.89em;color:#40566a;margin:0 0 1em}
.infer-controls{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,15rem),1fr));gap:.6em 1.4em;margin-bottom:.9em}
.infer-controls label{display:flex;justify-content:space-between;gap:.5em;font-weight:600}
.infer-controls output{color:var(--lab-ink);font-variant-numeric:tabular-nums}
.infer-controls input,.infer-controls select{width:100%;min-width:0;accent-color:var(--lab-ink);height:2.35em;cursor:pointer}
.infer-controls select,.infer-demo button{border:1px solid var(--lab-ink);border-radius:.35em;color:#134042;background:white;font:inherit;padding:.35em .6em}
.infer-demo button{font-weight:600;cursor:pointer;min-height:2.5em}
.infer-demo button:hover{background:var(--lab-pale)}
.infer-demo :focus-visible{outline:3px solid #a3470c;outline-offset:2px}
.infer-demo .infer-row{margin-bottom:.55em}
.infer-row .infer-axis{height:.75em;background:#e0e8e9;border-radius:.2em;overflow:hidden;margin-top:.15em}
.infer-row .infer-axis span{height:100%;display:block;background:var(--lab-ink)}
.infer-row .infer-axis .hatched{background:repeating-linear-gradient(125deg,#914412 0 3px,#fee4cb 3px 6px)}
.infer-demo .infer-result{font-weight:600;padding:.65em .8em;background:var(--lab-pale);border-left:4px solid var(--lab-ink);margin:.85em 0;overflow-wrap:anywhere}
@media print{.infer-demo{display:none}}
</style>
<script>
(() => {
document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll("[data-inference-lab][hidden]").forEach(mount);
}, {once:true});
function mount(root) {
  const id = root.dataset.inferenceLab;
  const element = (parent, tag, text, cls) => {
    const node = document.createElement(tag);
    if (text !== undefined) node.textContent = text;
    if (cls) node.className = cls;
    parent.append(node);
    return node;
  };
  const fmt = (x, digits=2) => x.toLocaleString("en-US", {maximumFractionDigits:digits});
  const percent = x => fmt(x*100)+"%";
  function setup(title, hint, fields, render) {
    element(root, "h4", title).id = id+"-title";
    root.setAttribute("aria-labelledby",id+"-title");
    element(root, "p", hint, "caption");
    const panel = element(root, "div", undefined, "infer-controls");
    const controls = fields.map(([key, label, start, range, unit=""]) => {
      const group = element(panel, "div");
      const caption = element(group, "label", label);
      const select = typeof range[0] === "string";
      const input = element(group, select ? "select" : "input");
      input.id = id + "-" + key;
      caption.htmlFor = input.id;
      if (select) {
        for (const name of range) element(input, "option", name);
      } else {
        input.type = "range";
        [input.min, input.max, input.step] = range;
      }
      const readout = select ? null : element(caption, "output");
      if (readout) readout.htmlFor.add(input.id);
      return {key, input, start, readout, unit};
    });
    const plot = element(root, "div", undefined, "infer-plot");
    const result = element(root, "p", undefined, "infer-result");
    result.setAttribute("role", "status");
    const reset = element(root, "button", "Reset example");
    reset.type = "button";
    function draw() {
      const values = {};
      for (const {input, key, readout, unit} of controls) {
        values[key] = readout ? input.valueAsNumber : input.value;
        if (readout) {
          readout.value = fmt(values[key], 4) + unit;
          input.setAttribute("aria-valuetext", readout.value);
        }
      }
      const rows = [];
      const summary = render(values, (label, share, marked=false) => rows.push({label, share, marked}));
      plot.replaceChildren();
      for (const {label, share, marked} of rows) {
        const entry = element(plot, "div", label, "infer-row");
        const axis = element(entry, "div", undefined, "infer-axis");
        axis.setAttribute("aria-hidden","true");
        const bar = element(axis, "span", undefined, marked ? "hatched" : "");
        bar.style.width = Math.max(0, Math.min(1, share))*100+"%";
      }
      result.textContent = summary;
    }
    function restore() {
      controls.forEach(({input, start}) => input.value = start);
      draw();
    }
    panel.addEventListener("input", draw);
    reset.addEventListener("click", restore);
    restore();
    root.hidden = false;
  }
  if (id === "tickets") setup("Which ticket survives?",
    "Invented distribution. The same draw is used each time. Stripes mark the selected ticket.",
    [
      ["temp","Temperature",1,[0.1,2,0.1]],
      ["policy","Policy","Top-p",["Top-p","Top-k","Min-p","Unfiltered","Greedy"]],
      ["p","Top-p or min-p",0.75,[0,1,0.01]],
      ["k","Top-k",2,[1,4,1]],
      ["draw","Uniform draw",0.8,[0,0.999,0.001]],
      ["mask","Legal symbols","All tickets",["All tickets","Exclude @2","End only","None"]]
    ], ({temp, policy, p, k, draw, mask}, row) => {
      const tickets = ["@2","@4","@3","@6"];
      if (mask === "End only") {
        row("End marker · 100%",1,true);
        return "Stop. The only legal continuation closes the ticket.";
      }
      if (mask === "None") return "No legal continuation. Report the conflict without issuing a ticket.";
      const weights = [0.50,0.24,0.16,0.10].map((x,i) => !i && mask === "Exclude @2" ? 0 : x**(1/temp));
      const sum = a => a.reduce((a,b) => a+b, 0);
      const total = sum(weights);
      const peak = Math.max(...weights);
      let mass = 0, kept = 0;
      const filtered = weights.map(x => {
        if (x === 0 || (policy === "Greedy" && kept) ||
            (policy === "Top-k" && kept >= k) ||
            (policy === "Min-p" && x/peak + 1e-12 < p) ||
            (policy === "Top-p" && kept && mass/total + 1e-12 >= p)) return 0;
        mass += x;
        kept++;
        return x;
      });
      let rolling = 0, selected;
      filtered.forEach((x,i) => {
        rolling += x/mass;
        const hit = x > 0 && !selected && draw < rolling - 1e-12;
        if (hit) selected = tickets[i];
        row(tickets[i] + " · " + (x ? percent(x/mass) : "excluded") + (hit ? " · selected" : ""),x/mass,hit);
      });
      return "Print " + selected + ". " + (selected === "@3" ? "Correct." : "Wrong stop.") +
        " Chance of @3 is " + percent(filtered[2]/mass) + ". Retained mass before normalization: " + percent(mass/total) + ".";
    });

  if (id === "attention") setup("Reveal one position at a time",
    "One scalar query. A later value can only affect a row that is allowed to see it.",
    [
      ["position","Query position",2,[0,2,1]],
      ["query","Query",1,[-2,2,0.25]],
      ["value","Value at position 2",8,[0,100,1]],
      ["mask","Visibility","Causal",["Causal","Broken · all positions"]]
    ], ({position, query, value, mask}, row) => {
      const unscaled = [1,3,2].map((key,i) => i > position && mask === "Causal" ? 0 : key**query);
      const total = unscaled.reduce((a,b) => a+b);
      const values = [2,6,value];
      let mixed = 0;
      unscaled.forEach((x,i) => {
        const w = x/total;
        row("Position "+i+" · value "+values[i]+" · "+(w ? percent(w) : "masked")+
          (w && i > position ? " · future leak" : ""),w,i>position);
        mixed += w*values[i];
      });
      return "Mixed value "+fmt(mixed,4)+". Weights sum to 1 before rounding. "+
        (mask !== "Causal" && position<2 ? "Future values leaked into this row." : "No future position contributes.");
    });

  if (id === "fit") setup("Will the next passenger fit?",
    "Illustrative memory plan. The striped bar counts cache for all passengers. All bars use the device capacity as their scale and stop at its edge.",
    [
      ["params","Parameters",4,[1,40,1]," B"],
      ["bits","Bits per weight",4,[2,16,2]],
      ["layers","Layers",32,[1,96,1]],
      ["heads","KV heads",8,[1,32,1]],
      ["width","Head width",128,[32,256,32]],
      ["bytes","Bytes per KV element",2,[1,4,1]],
      ["length","Live positions",8192,[256,131072,256]],
      ["batch","Passengers",8,[1,32,1]],
      ["extra","Other allocations",2,[0,12,0.25]," GiB"],
      ["reserve","Required headroom",1,[0,8,0.25]," GiB"],
      ["capacity","Capacity",12,[1,96,1]," GiB"]
    ], ({params, bits, layers, heads, width, bytes, length, batch, extra, reserve, capacity}, row) => {
      const weights = params*1e9*bits/8/2**30;
      const single = 2*layers*heads*width*bytes*length/2**30;
      const free = capacity - weights - extra - reserve;
      const slack = free - batch*single;
      for (const [label,x] of [["Packed weights",weights],["KV cache",batch*single],["Other allocations",extra],["Required headroom",reserve]]) {
        row(label+" · "+fmt(x,4)+" GiB",x/capacity,label==="KV cache");
      }
      return (slack>=0 ? "Fits with "+fmt(slack,4)+" GiB spare." : "Over budget by "+fmt(-slack,4)+" GiB.")+
        " Up to "+Math.max(0,Math.floor(free/single))+" whole histories under these assumptions.";
    });

  if (id === "roof") setup("Which resource sets the floor?",
    "Illustrative dense projections with one shared 8 GB weight read. Longer histories add example cache traffic at 128 KiB per position per sequence. Attention arithmetic is omitted.",
    [
      ["tokens","Batch size",32,[1,256,1]],
      ["context","Cached positions",0,[0,32768,256]],
      ["compute","Math ceiling",100,[10,400,10]," TFLOP/s"],
      ["rate","Memory ceiling",1000,[100,4000,100]," GB/s"]
    ], ({tokens, context, compute, rate}, row) => {
      const math = 8*tokens/compute;
      const memory = 1000*(8+context*131072*tokens/1e9)/rate;
      const time = Math.max(math,memory);
      row("Arithmetic · "+fmt(math,4)+" ms",math/time);
      row("Transfers · "+fmt(memory,4)+" ms",memory/time,true);
      return (math === memory ? "At the crossover." : math>memory ? "Arithmetic sets the floor." : "Transfers set the floor.")+
        " At least "+fmt(time,4)+" ms per step. At most "+fmt(1000*tokens/time)+" tokens/s across the batch, "+fmt(1000/time)+" per person.";
    });

  if (id === "quant") setup("Which destination wins?",
    "Illustrative symmetric grid. Bar length shows absolute error on a scale from 0 to 1.4. Stripes mark weights outside the chosen radius. A tie goes to the other ticket.",
    [
      ["bits","Bits per weight",3,[2,8,1]],
      ["radius","Grid radius",1.4,[0.1,2,0.01]]
    ], ({bits,radius}, row) => {
      const limit = 2**(bits-1)-1;
      const step = radius/limit;
      let error = 0;
      const [score] = [0.52,0.48,0.13,-1.39].map(x => {
        // Decimal inputs in hundredths allow exact half-way decisions as integers.
        const units = Math.round(Math.abs(x)*100)*limit;
        const range = Math.round(radius*100);
        const code = Math.sign(x)*Math.min(limit,Math.floor((2*units+range)/(2*range)));
        const value = code*step;
        const delta = Math.abs(x-value);
        const clipped = Math.abs(x)>radius;
        row(x+" → code "+code+" → "+fmt(value,4)+" · error "+fmt(delta,4)+
          (clipped ? " · outside range" : ""),delta/1.4,clipped);
        error += delta;
        return value;
      });
      return (score>0.50+1e-12 ? "Correct ticket." : "Wrong ticket.")+
        " First score "+fmt(score,4)+" against 0.50. Mean absolute error "+fmt(error/4,4)+".";
    });
  if (id === "draft") setup("When is a draft worth buying?",
    "Illustrative conditional agreement, no early stopping. Bars compare milliseconds for the same expected output. Stripes mark the proposed cycle.",
    [
      ["pass","Agreement",80,[0,100,1],"%"],
      ["count","Draft length",3,[1,10,1]],
      ["draft","Draft per token",5,[0,30,1]," ms"],
      ["verify","Check and repair",35,[1,120,1]," ms"],
      ["ordinary","Ordinary step",20,[1,80,1]," ms"]
    ], ({pass,count,draft,verify,ordinary}, row) => {
      let expected = 1;
      for (let i=1;i<=count;i++) expected += (pass/100)**i;
      const cycle = draft*count + verify;
      const base = expected*ordinary;
      const scale = Math.max(base,cycle);
      row("Ordinary · "+fmt(base,3)+" ms",base/scale);
      row("Draft and check · "+cycle+" ms",cycle/scale,true);
      const comparison = Math.abs(base-cycle)<1e-9 ? "Tie." : base>cycle ? "Draft wins." : "Ordinary wins.";
      return comparison+" Expect "+fmt(expected,4)+" committed tokens per cycle, including one correction or bonus. Relative throughput "+fmt(base/cycle,4)+"×.";
    });

  if (id === "blocks") setup("Can the passengers share that block?",
    "Four slots per block. Bars count occupied slots. Stripes mark a block with two readers. Released blocks return to the free pool immediately.",
    [
      ["length","Common positions",7,[1,12,1]],
      ["event","Last event","Append X",["Prefill","Fork","Append X","Append Y","Release first","Release both"]],
      ["identity","Reuse check","Match",["Match","Adapter changed","Different tenant"]]
    ], ({length,event,identity},row) => {
      const steps = ["Prefill","Fork","Append X","Append Y","Release first","Release both"];
      const step = steps.indexOf(event);
      const blocks = [];
      let copied = 0;
      function allocate(values=[]) {
        const b = {name:String.fromCharCode(65+blocks.length),values,refs:1};
        blocks.push(b);
        return b;
      }
      function append(list,token) {
        let last = list.at(-1);
        if (!last || last.values.length===4) {
          last = allocate();
          list.push(last);
        } else if (last.refs>1) {
          last.refs--;
          copied += last.values.length;
          last = allocate([...last.values]);
          list[list.length-1] = last;
        }
        last.values.push(token);
      }
      function prefill() {
        const list = [];
        for (let i=1;i<=length;i++) append(list,i);
        return list;
      }
      const first = prefill();
      let second = [];
      const shared = identity==="Match";
      if (step>=1) {
        if (shared) second = first.map(b=>{b.refs++;return b;});
        else second = prefill();
      }
      if (step>=2) append(first,"X");
      if (step>=3) append(second,"Y");
      if (step>=4) for (const b of first) b.refs--;
      if (step>=5) for (const b of second) b.refs--;
      const live = blocks.filter(b=>b.refs>0);
      for (const b of live) row(b.name+" · "+b.values.join(" ")+" · "+b.refs+(b.refs===1?" reader":" readers"),b.values.length/4,b.refs>1);
      const entries = live.reduce((n,b)=>n+b.values.length,0);
      const verdict = step===0 ? "Prefix ready." : shared ? "Reuse allowed." : "Reuse denied. Second passenger starts fresh.";
      return verdict+" "+entries+" live entries, "+(4*live.length-entries)+" unused slots. "+copied+
        " copied on write. "+(blocks.length-live.length)+" blocks released.";
    });
  if (id === "queue") setup("Who waits for a long prompt?",
    "Illustrative arrivals. Each bar shows the delay charged to the promise, scaled to the largest observed delay or limit. Stripes mark a miss. Every completed answer is assumed correct.",
    [
      ["policy","Batch policy","Chunked",["Chunked","Continuous · whole prompt","Static"]],
      ["limit","Chunk limit",2,[1,8,1]," tokens"],
      ["admit","New requests","Both",["Both","Decline long","Decline short"]]
    ], ({policy,limit,admit},row) => {
      const jobs = [{name:"Long", left:8, at:0, deadline:17}, {name:"Short", left:2, at:1, deadline:8}];
      const active = jobs.filter(j=>admit.toLowerCase()!=="decline "+j.name.toLowerCase());
      let t=0, remaining=3;
      const gaps=[];
      if (policy==="Static") {
        gaps.push(2,2,2);
        t=6+1+active.reduce((n,j)=>n+j.left,0);
        for (const j of active) j.finish=t;
      } else {
        while (remaining || active.some(j=>j.left)) {
          const job = active.filter(j=>j.left&&j.at<=t).sort((a,b)=>a.left-b.left||a.at-b.at)[0];
          const take = job ? Math.min(job.left,policy==="Chunked"?limit:8) : 0;
          const duration = 1+take+(remaining>0?1:0);
          if (remaining>0) { gaps.push(duration); remaining--; }
          t+=duration;
          if (job) {
            job.left-=take;
            if (!job.left) job.finish=t;
          }
        }
      }
      const worst = Math.max(...gaps);
      const scale = Math.max(17,worst,...active.map(j=>j.finish-j.at));
      row("Reader · gaps "+gaps.join(", ")+" ms · "+(worst<=5?"met":"late"),worst/scale,worst>5);
      let met = Number(worst<=5);
      for (const j of jobs) {
        if (!j.finish) {row(j.name+" · declined",0);continue;}
        const wait = j.finish-j.at;
        met+=Number(wait<=j.deadline);
        row(j.name+" · "+wait+" ms · "+(wait<=j.deadline?"met":"late"),wait/scale,wait>j.deadline);
      }
      const waits = active.map(j=>j.finish-j.at);
      const ratios = [worst/5,...active.map(j=>(j.finish-j.at)/j.deadline)];
      return met+" of 3 promises met. "+(active.length+1)+" completed. "+(2-active.length)+" declined. Trace ends at "+t+
        " ms. Worst admitted delay relative to its promise: "+fmt(Math.max(...ratios))+
        "×. New arrivals’ p95 wait to completion is "+Math.max(...waits)+" ms, the maximum of only "+waits.length+".";
    });

  if (id === "adaptive") setup("What should the next balance request buy?",
    "Invented gains per request, assuming no queue. Bars show expected correct answers per 100. Stripes mean the action is unavailable or too slow. Costs are subtracted only in the decision below.",
    [
      ["budget","Spare time",40,[0,100,5]," ms"],
      ["price","Cost per second",1,[0,20,0.5]," answers"],
      ["tool","Tool permission","Allowed",["Allowed","Unavailable"]],
      ["harm","Check regressions",1,[0,20,1]," / 100"]
    ], ({budget,price,tool,harm},row) => {
      let best="Stop", benefit=0;
      for (const [name,right,ms] of [["Stop",20,0],["Check",24-harm,20],["Revise",22,40],["Tool",97,60]]) {
        const blocked = ms>budget || (name==="Tool" && tool!=="Allowed");
        row(name+" · "+right+" right · "+ms+" ms"+(blocked?" · excluded":""),right/100,blocked);
        const value=(right-20)/100-price*ms/1000;
        if (!blocked && value>benefit+1e-12) {benefit=value;best=name;}
      }
      return best+". Estimated net benefit "+fmt(benefit,4)+" correct answers per request over stopping. Ties favor lower cost.";
    });

  if (id === "bill") setup("Price the whole run",
    "Illustrative 30-minute run on two devices. The base fee includes all time spent retrying. The verifier charges $0.002 for each attempt. Energy is for the whole run.",
    [
      ["fee","Device USD / hour",1.2,[0,10,0.1]],
      ["retry","Extra attempts",10,[0,200,1]],
      ["accepted","Correct in time",80,[0,100,1]," / 100"],
      ["busy","Busy time",75,[0,100,1],"%"],
      ["meter","Energy",0.4,[0,3,0.05]," kWh"],
      ["mode","Electricity","Included",["Included","Separate · $0.20 per kWh"]]
    ], ({fee,retry,accepted,busy,meter,mode},row) => {
      const usage = fee*busy/100, idle=fee-usage;
      const verifier = .002*(100+retry);
      const power = mode==="Included"?0:meter*.20;
      const total = fee+verifier+power;
      for (const [name,value] of [["Busy rental",usage],["Idle rental",idle],["Verifier",verifier],["Extra electricity",power]]) {
        row(name+" · $"+fmt(value,4),value/total,name==="Idle rental");
      }
      return "$"+fmt(total,4)+" spent, "+accepted+" accepted. "+(accepted?
        "$"+fmt(total/accepted,6)+" per success. "+fmt(1000*meter/accepted,3)+" Wh per success.":
        "Cost and energy per success are undefined.");
    });

  if (id === "state") setup("How much state is still live?",
    "One illustrative layer and one attention head at 512 bytes per cached position. The recurrent model keeps a fixed 16 KiB state. Bars compare live memory, never execution speed. Inputs arrive after prefill.",
    [
      ["initial","Start positions",100,[0,4096,1]],
      ["added","New inputs",4,[1,512,1]],
      ["window","Window",32,[1,512,1]]
    ], ({initial,added,window},row) => {
      const full = initial+added, local = Math.min(full,window);
      const scale = Math.max(full/2,16);
      let pairs = 0;
      for (let i=1;i<=added;i++) pairs += Math.min(window,initial+i);
      const dense = added*initial+added*(added+1)/2;
      row("Dense · "+fmt(full/2)+" KiB · "+fmt(dense)+" pairs",full/2/scale);
      row("Windowed · "+fmt(local/2)+" KiB · "+fmt(pairs)+" pairs",local/2/scale);
      row("Recurrent · 16 KiB · "+added+" updates",16/scale,true);
      return (full-local)+" positions outside the final window. State size alone cannot tell you which facts the model can recover.";
    });
}
})();
</script>
```
