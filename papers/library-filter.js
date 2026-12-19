// Use the same links that remain readable when scripts are unavailable.
(() => {
  const form = document.getElementById("paper-filters");
  const entries = [...document.querySelectorAll("article.paper-entry")];
  if (!form || !entries.length) return;
  const {terms, kind, owner} = form.elements;
  const status = form.querySelector('[role="status"]');
  const chapters = new Map();
  const groups = new Map();
  const rows = entries.map(article => {
    const links = [...article.querySelectorAll("details a")];
    for (const link of links) chapters.set(link.getAttribute("href"), link.textContent);
    const section = article.closest("section");
    if (section && !groups.has(section)) {
      const message = document.createElement("p");
      message.textContent = "No matches in this section.";
      section.append(message);
      groups.set(section, message);
    }
    return {
      article, section, role: article.dataset.role,
      terms: [...article.querySelectorAll("h3, small, .paper-id, .paper-layer")].map(node => node.textContent).join(" ").toLowerCase(),
      routes: links.map(link => link.getAttribute("href"))
    };
  });
  for (const [path, title] of [...chapters].sort((a, b) => a[1].localeCompare(b[1]))) {
    owner.add(new Option(title, path));
  }
  function filter() {
    const words = terms.value.trim().toLowerCase().split(/\s+/);
    const visible = new Set();
    let count = 0;
    for (const row of rows) {
      row.article.hidden = !((!kind.value || kind.value === row.role) &&
        (!owner.value || row.routes.includes(owner.value)) &&
        words.every(word => row.terms.includes(word)));
      if (!row.article.hidden) {
        count++;
        visible.add(row.section);
      }
    }
    for (const [section, message] of groups) message.hidden = visible.has(section);
    status.textContent = count ? `Showing ${count} of ${rows.length} papers.` :
      "No matches. Try a shorter term or clear the filters.";
  }
  form.addEventListener("submit", event => event.preventDefault());
  form.addEventListener("input", filter);
  form.addEventListener("change", filter);
  form.addEventListener("reset", () => setTimeout(filter, 0));
  window.addEventListener("pageshow", filter);
  filter();
  form.hidden = false;
})();
