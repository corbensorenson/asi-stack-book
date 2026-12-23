// Load Quarto's renderer once, even on pages with several diagrams.
// Keep the source available if the reader is offline or a download fails.
(() => {
  const runtime = document.currentScript.dataset.runtime;
  const renderer = new URL('render-diagrams.js',document.currentScript.src);
  const diagrams = [...document.querySelectorAll('pre.mermaid-js')];
  if (!diagrams.length) return;
  const script = src => new Promise((resolve, reject) => {
    const tag = document.createElement('script');
    tag.onload = resolve;
    tag.onerror = reject;
    tag.src = src;
    document.head.append(tag);
  });
  let observer, started = false;
  async function render() {
    if (started) return;
    started = true;
    observer?.disconnect();
    try {
      await script(runtime);
      await script(renderer.href);
      window.dispatchEvent(new Event('atlas-diagrams'));
    } catch {
      for (const diagram of diagrams) {
        diagram.style.display = 'block';
        diagram.style.visibility = 'visible';
        diagram.tabIndex = 0;
      }
    }
  }
  if (!('IntersectionObserver' in window)) return render();
  observer = new IntersectionObserver(entries => {
    if (entries.some(e => e.isIntersecting)) render();
  }, {rootMargin:'900px 0px'});
  for (const diagram of diagrams) observer.observe(diagram.parentElement);
  window.addEventListener('beforeprint', render, {once:true});
})();
