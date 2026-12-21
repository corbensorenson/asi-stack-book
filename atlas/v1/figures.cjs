const { chromium } = require("playwright"),
  fs = require("fs"),
  path = require("path");
(async () => {
  const b = await chromium.launch({
    executablePath: process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE,
  });
  try {
    const p = await b.newPage();
    await p.addScriptTag({
      path: path.resolve(
        process.argv[2],
        "reader/site_libs/quarto-diagram/mermaid.min.js",
      ),
    });
    await p.evaluate(() =>
      mermaid.initialize({
        startOnLoad: false,
        securityLevel: "strict",
        flowchart: { htmlLabels: false },
        theme: "base",
        themeVariables: {
          primaryColor: "#ebf2ff",
          primaryTextColor: "#131f3b",
          primaryBorderColor: "#4469ef",
          lineColor: "#587799",
          fontFamily: "Arial",
        },
      }),
    );
    for (let i = 1; i <= 26; i++) {
      let file = "dist/data/units/" + i + ".json",
        u = JSON.parse(fs.readFileSync(file));
      for (let [j, s] of u.sections.entries()) {
        if (!s.html.includes("<pre>")) continue;
        const id = "diagram" + i + "s" + j;
        const { svg, title, desc } = await p.evaluate(
          async ([html, id]) => {
            const d = new DOMParser().parseFromString(html, "text/html"),
              code = d.querySelector("pre").textContent;
            const svg = (await mermaid.render(id, code)).svg;
            return {
              svg,
              title: code.match(/accTitle: (.*)/)[1],
              desc: code.match(/accDescr: (.*)/)[1],
            };
          },
          [s.html, id],
        );
        if (/<script|https?:\/\/(?!www.w3.org)/i.test(svg)) throw Error(id);
        fs.writeFileSync("dist/data/" + id + ".svg", svg);
        console.log(id, title);
        s.html = s.html.replace(
          /<pre>.*?<\/pre>/s,
          `<a class="diagram" href="data/${id}.svg" target="_blank"><img src="data/${id}.svg" alt="${title}">Open full diagram</a><p>${desc}</p>`,
        );
        fs.writeFileSync(file, JSON.stringify(u));
      }
    }
  } finally {
    await b.close();
  }
})();
