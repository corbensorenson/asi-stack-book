const fs = require("fs");
const data = (name) =>
  JSON.parse(fs.readFileSync("dist/data/" + name + ".json"));
const book = data("book"),
  map = data("map"),
  models = data("models"),
  technical = data("technical");
if (
  book.units.length !== 26 ||
  book.sha !== map.sha ||
  book.sha !== technical.source_commit
)
  throw Error("Edition changed or revision mismatch");
const index = JSON.parse(fs.readFileSync("dist/agent-index.json"));
if (index.source_commit !== book.sha) throw Error("Agent revision mismatch");
const units = book.units.map((u) => {
  const parsed = data("units/" + u.id);
  if (
    !u.title ||
    parsed.sha !== book.sha ||
    map.nodes[u.id - 1].unit !== u.title ||
    parsed.sections.some((s) => !s.text || !s.url.startsWith(u.url + "#"))
  )
    throw Error("Review unit " + u.id);
  return {
    ...parsed,
    sections: parsed.sections.map(({ html, ...text }) => text),
  };
});
const out = {
  index: { ...index, usage: index.usage },
  units,
  map,
  models,
  technical,
};
fs.writeFileSync("dist/guide.json", JSON.stringify(out));
console.log(
  "Exported",
  units.reduce((s, u) => s + u.sections.length, 0),
  "Reader sections",
);
