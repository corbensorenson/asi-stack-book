// Run with a reviewed assembled book and cheerio + lucide-static installed. No writes to the book.
const fs = require("fs"),
  { load } = require("cheerio"),
  source = process.argv[2],
  base = "https://corbensorenson.github.io/asi-stack-book/",
  read = (f) => fs.readFileSync(source + "/" + f, "utf8"),
  write = (f, data) =>
    fs.writeFileSync("dist/data/" + f + ".json", JSON.stringify(data)),
  sha = JSON.parse(read("agent-index.json")).source_commit;
const units = [],
  names = fs
    .readdirSync(source + "/reader/chapters")
    .filter((x) => x.endsWith(".html"))
    .sort();
for (const [i, name] of names.entries()) {
  let file = "reader/chapters/" + name,
    url = base + file,
    $ = load(read(file)),
    title = $("h1 .chapter-title").text().trim(),
    sec = [],
    links = new Set();
  $(
    "script,style,nav,button,noscript,.header-section-number,.anchorjs-link",
  ).remove();
  $("main > section").each((j, e) => {
    const el = $(e),
      id = e.attribs.id,
      h = el.find("h2").first(),
      heading = h.text().trim();
    if (!id || !heading) throw new Error(name);
    h.remove();
    el.find("*").each((_, z) => {
      const href = z.attribs.href;
      if (z.name === "a" && href) {
        const dest = new URL(href, url),
          idx =
            dest.origin === new URL(base).origin &&
            dest.pathname.includes("/reader/chapters/")
              ? names.indexOf(dest.pathname.split("/").pop())
              : -1;
        if (idx >= 0 && idx !== i) links.add(idx + 1);
        z.attribs =
          idx >= 0 && !dest.hash
            ? { href: "#read/" + (idx + 1) }
            : dest.protocol === "https:"
              ? { href: dest.href, target: "_blank", rel: "noopener" }
              : {};
      } else
        z.attribs = Object.fromEntries(
          Object.entries(z.attribs).filter(([a]) =>
            ["rowspan", "colspan", "scope"].includes(a),
          ),
        );
    });
    el.find("table").each((_, t) => $(t).wrap('<div class="overflow"></div>'));
    sec.push({
      id,
      heading,
      html: el.html(),
      text: el.text().replace(/\s+/g, " ").trim(),
      url: url + "#" + id,
    });
  });
  if (!sec.length) throw Error(name);
  const index = {
    id: i + 1,
    title,
    url,
    links: [...links],
    words: sec.reduce((s, r) => s + r.text.split(" ").length, 0),
    sections: sec.map(({ id, heading, url }) => ({ id, heading, url })),
  };
  units.push(index);
  write("units/" + (i + 1), { sha, ...index, sections: sec });
}
write("book", { sha, base, units });
write("models", JSON.parse(read("architecture/layers.json")));
write("technical", JSON.parse(read("agent/chapters.json")));
write(
  "icons",
  Object.fromEntries(
    "sun moon monitor search book-open book bookmark check chevron-down chevron-up chevron-right chevron-left terminal square-terminal waypoints network layers layers-3 library git-compare-arrows x menu download copy external-link file-json sliders-horizontal workflow cpu command list filter rotate-ccw plus minus scan target circle-help panel-left type binary chart-no-axes-column code-xml crosshair share-2 route eye grid-2x2"
      .split(" ")
      .map((n) => [
        n,
        fs
          .readFileSync(
            require.resolve("lucide-static/icons/" + n + ".svg"),
            "utf8",
          )
          .replace(/<!--.*?-->/gs, "")
          .trim(),
      ]),
  ),
);
console.log(
  units
    .map(
      (u) =>
        u.id + " " + u.sections.length + " " + u.links.length + " " + u.title,
    )
    .join("\n"),
);
