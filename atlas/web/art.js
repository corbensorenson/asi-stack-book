const seq = (n, fn) => Array.from({ length: n }, (_, i) => fn(i)).join(""),
  line = (p, c = "#4a79ef", w = 1, o = 1, more = "") =>
    `<path d="M${p}" stroke="${c}" stroke-width="${w}" opacity="${o}" fill="none" ${more}/>`,
  circle = (p, r, c, o = 1) =>
    `<circle cx="${p[0]}" cy="${p[1]}" r="${r}" fill="${c}" opacity="${o}"/>`;
function generator(x = 2342) {
  return () => (x = (x * 16807) % 2147483647) / 2147483647;
}
export function stack() {
  const rnd = generator(),
    P = (u, v, z = 0) =>
      [(u - v) * 9.6, (u + v - 20) * 3.7 - z].map((k) => +k.toFixed(1)),
    W = (u, v) =>
      P(
        u,
        v,
        5 +
          45 * Math.exp(-((u - 12) ** 2 + (v - 10) ** 2) / 24) +
          12 * Math.sin(u * 0.39 + v * 0.28) * Math.sin(v * 0.25),
      );
  const base = `<defs>
 <linearGradient id="glass" x2="0.7" y2="1"><stop stop-color="#f1fbff" stop-opacity=".91"/><stop offset=".45" stop-color="#c3dbff" stop-opacity=".78"/><stop offset="1" stop-color="#eaf4ff" stop-opacity=".97"/></linearGradient>
 <linearGradient id="edge"><stop stop-color="#cadaff"/><stop offset=".48" stop-color="#5f94fc"/><stop offset=".51" stop-color="#2556ed"/><stop offset="1" stop-color="#9cc4ff"/></linearGradient>
 <linearGradient id="azure" x2=".8" y2="1"><stop stop-color="#a1ceff"/><stop offset=".55" stop-color="#477dfc"/><stop offset="1" stop-color="#1349e6"/></linearGradient>
 <filter id="blur" x="-50%" y="-100%" width="200%" height="300%"><feGaussianBlur stdDeviation="13"/></filter>
 </defs>`;
  const wires = seq(44, (i) => {
    let p = P(rnd() * 19, rnd() * 19);
    return (
      line(p + "v270", "#638ff4", 0.8, 0.37, 'stroke-dasharray="2 3"') +
      circle([p[0], p[1] + rnd() * 258], 1.9, "#3562ee")
    );
  });
  function plane(i) {
    const deep = i === 2,
      ink = deep ? "#bfe7ff" : "#467cff";
    let mesh = seq(21, (k) =>
      line(
        P(k, 0) + "L" + P(k, 20) + "M" + P(0, k) + "L" + P(20, k),
        ink,
        0.55,
        deep ? 0.65 : 0.42,
      ),
    );
    let pattern = "";
    if (i === 0) {
      pattern =
        seq(37, (j) => {
          let v = 1 + j * 0.5;
          return `<path d="M${seq(61, (k) => W(1 + k * 0.3, v) + " ")}" fill="none" stroke="#2253ec" stroke-width="1.04" opacity=".76"/>`;
        }) +
        seq(37, (j) =>
          line(
            seq(61, (k) => W(1 + j * 0.5, 1 + k * 0.3) + " "),
            "#386bfa",
            0.85,
            0.72,
          ),
        ) +
        seq(25, () => {
          let p = W(2 + rnd() * 16, 2 + rnd() * 16);
          return circle(p, 3.8, "white") + circle(p, 2.6, "#154de2");
        });
    } else if (i === 1) {
      const pts = Array.from({ length: 37 }, () =>
        P(1 + rnd() * 18, 1 + rnd() * 18),
      );
      pattern =
        pts
          .map((p, j) =>
            pts
              .slice(j + 1)
              .filter((q) => Math.hypot(q[0] - p[0], q[1] - p[1]) < 67)
              .map((q) => line(p + "L" + q, "#164dd9", 0.88, 0.76))
              .join(""),
          )
          .join("") +
        pts
          .map((p) => circle(p, 4.2, "white") + circle(p, 3.1, "#154bdb"))
          .join("");
    } else if (deep) {
      pattern = seq(135, () => {
        const x = Math.floor(rnd() * 20),
          y = Math.floor(rnd() * 20);
        return `<path fill="#ccefff" opacity="${rnd() * 0.85}" d="M${P(x, y)}l9.6 3.7 -9.6 3.7 -9.6 -3.7Z"/>`;
      });
    } else if (i === 3) {
      pattern = seq(9, (k) =>
        seq(9, (l) => {
          let p = P(2 + k * 2, 2 + l * 2);
          return `<g transform="translate(${p})"><path fill="#4479ee" d="M-7 0 0 3 7 0v4l-7 3 -7 -3Z"/><path fill="${rnd() > 0.54 ? "#96baff" : "#e2efff"}" stroke="#5a88ee" stroke-width=".7" d="M-7 0 0-3 7 0 0 3Z"/></g>`;
        }),
      );
    } else {
      pattern = seq(46, () => {
        let p = P(rnd() * 18 + 1, rnd() * 18 + 1),
          d = rnd() > 0.5 ? 1 : -1;
        return (
          line(p + `l${d * 19} 7.4 h18`, "#2158d5", 1, 0.65) +
          circle(p, 1.9, "#174fee")
        );
      });
    }
    const label = ["Reasoning", "Planning", "Memory", "Perception", "Compute"][
        i
      ],
      right = i % 2 === 0,
      d = right ? 1 : -1,
      x = d * 156;
    return `<a href="#map/${[13, 12, 14, 10, 24][i]}" aria-label="Explore ${label}" transform="translate(0 ${i * 68})"><g class="sheet">
 <path d="M-192 1 0 -73 192 1 0 75Z" transform="translate(0 19)" fill="#215bee" opacity=".23" filter="url(#blur)"/>
 <path d="M-192 0 0 73 192 0v8L0 82 -192 8Z" fill="${deep ? "#113ed7" : "url(#edge)"}" stroke="#4076ef" stroke-width=".8"/>
 <path d="M-192 0 0 -74 192 0 0 74Z" stroke-linejoin="round" stroke="${deep ? "#1850ef" : "#71a1f5"}" stroke-width="2" fill="${deep ? "url(#azure)" : "url(#glass)"}"/>
 ${mesh}${pattern}
 ${line("-192 0 0 74 192 0", "#fff", 1.35, 0.92)}
 ${seq(4, (j) => circle(P(1 + 18 * (j % 2), 1 + 18 * (j >> 1)), 2.1, deep ? "white" : "#537bf8"))}
 </g><g class="callout">${line([x, 0] + `h${d * 43}l${d * 17} -17h${d * 12}`, "currentColor", 0.9, 0.65)}${circle([x, 0], 3, "#2356eb")}<text x="${d * 234}" y="-13" text-anchor="${right ? "start" : "end"}">${label}</text></g></a>`;
  }
  return `<svg role="group" aria-label="Explore five aspects of intelligence" class="stack" viewBox="-340 -111 680 493">${base}<g pointer-events="none">${seq(4, (j) => line(P(20 * (j % 2), 20 * (j >> 1), 40) + "v360", "#4e76c6", 1, 0.58, 'stroke-dasharray="4 5"'))}${wires}</g>${seq(5, (i) => plane(4 - i))}</svg>`;
}
export function thumb(i) {
  const r = generator(841),
    c = ["#345cf4", "#7339d6", "#078a89"][i];
  let t = "";
  if (i === 0) {
    for (let k = 23; k >= 0; k--)
      for (let d of [-1, 1]) {
        t += `<path transform="translate(0 ${k * 0.75}) scale(${d} 1)" d="M0 44 Q28 ${18 + k * 0.8} 100 ${15 + k} L77 ${-52 + k} Q30 ${-56 + k * 0.87} 0 -31Z" fill="var(--paper)" stroke="${c}" stroke-width=".9"/>`;
      }
    for (let d of [-1, 1])
      for (let j = 0; j < 13; j++)
        t += line(
          [d * 10, j * 5 - 31] +
            `q${d * 24} -15 ${d * (j % 4 === 3 ? 42 : 61 + j)} -15`,
          c,
          1,
          0.6,
        );
  } else if (i === 1) {
    for (let k = 0; k < 3; k++) {
      const x = -82 + k * 82,
        y = 30;
      t += seq(
        [6, 10, 8][k],
        (j) =>
          `<g transform="translate(${x} ${y - j * 9})"><path d="M-35 0 0 14 35 0v4L0 18 -35 4Z" fill="${c}" opacity=".72"/><path d="M-35 0 0 -14 35 0 0 14Z" fill="${j % 4 === 2 ? c : "#e2d6ff"}" stroke="${c}"/></g>`,
      );
    }
  } else {
    const nodes = Array.from({ length: 53 }, (_, i) => {
      let a = i * 2.4,
        d = 17 * Math.sqrt(i);
      return [Math.cos(a) * d * 1.32, Math.sin(a) * d * 0.56];
    });
    t =
      nodes
        .map((p, i) =>
          nodes
            .slice(i + 1)
            .filter((q) => Math.hypot(q[0] - p[0], q[1] - p[1]) < 55)
            .map((q) => line(p + "L" + q, c, 0.84, 0.65))
            .join(""),
        )
        .join("") +
      nodes
        .map(
          (p, i) =>
            circle(p, i % 5 ? 2 + r() * 2 : 8, "var(--paper)") +
            circle(p, i % 5 ? 2.8 : 6, c),
        )
        .join("");
  }
  return `<svg aria-hidden="true" viewBox="-180 -85 360 170">${t}</svg>`;
}
