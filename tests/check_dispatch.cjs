// Exercise the actual form handler with a minimal DOM. Browser checks cover layout.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const html = fs.readFileSync(process.argv[2], "utf8");
const nodes = new Map(Array.from(html.matchAll(/\bid="([^"]+)"/g), m => [m[1], {dataset:{}}]));
const form = nodes.get("settings");
form.addEventListener = (event, fn) => { form[event] = fn; };
form.values = {source:"copy", grant:"dispatch", spare:"no", lag:2};
class FormData {
  constructor(input) { assert.equal(input, form); }
  get(key) { return form.values[key]; }
}
vm.runInNewContext(html.split("<script>")[1].split("</script>")[0], {
  FormData, document:{getElementById:id=>nodes.get(id)}, requestAnimationFrame:fn=>fn()
}, {timeout:1000});
for(const source of ["clerk","copy"]) for(const grant of ["dispatch","none"])
for(const spare of ["yes","no"]) for(let lag=0;lag<=6;lag++) {
  form.values={source,grant,spare,lag};
  form.input();
  const seat = source==="clerk" && grant==="dispatch" && lag+1<=5;
  const expected = seat ? "One seat is enough" :
    spare==="yes" ? "Both rides can be confirmed" : "No guaranteed confirmation";
  assert.equal(nodes.get("verdict").textContent,expected,JSON.stringify(form.values));
  assert.equal(nodes.get("board").dataset.open,seat || spare==="yes" ? "yes":"no");
}
console.log("56 dispatch decisions verified.");
