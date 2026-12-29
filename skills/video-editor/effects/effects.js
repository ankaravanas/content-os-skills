/* Every effect draws into two layers: `back` sits behind the person, `front` over everything.
   Times are seconds from the start of the effect. No clocks and no random numbers, so every render is the same. */
const ICONS = {
  check: '<path d="m5 12.5 4.5 4.5L19 7.5"/>', cross: '<path d="M6 6l12 12M18 6 6 18"/>',
  spark: '<path d="M11 4l2 6 6 2-6 2-2 6-2-6-6-2 6-2z"/><path d="M19 3v4M17 5h4"/>',
  chat: '<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20.5l1.2-4.7A8 8 0 1 1 21 12z"/>',
  bell: '<path d="M6 16V11a6 6 0 0 1 12 0v5l2 2H4zM10 21h4"/>', mail: '<rect x="3" y="5" width="18" height="14" rx="2.5"/><path d="m4 7 8 6 8-6"/>',
  cart: '<path d="M3 4h2.5l2.2 10.5h10.6L20 7.5H6.2"/><circle cx="9" cy="19" r="1.4"/><circle cx="17" cy="19" r="1.4"/>',
  calendar: '<rect x="4" y="5" width="16" height="16" rx="2.5"/><path d="M4 10h16M8 3v4M16 3v4"/>', clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/>',
  user: '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4.4 3.6-7 8-7s8 2.6 8 7"/>', heart: '<path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.5A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/>',
  file: '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4M9 12h6M9 16h6"/>', search: '<circle cx="11" cy="11" r="6.5"/><path d="m16 16 5 5"/>',
  bolt: '<path d="M13 2 4 14h7l-1 8 9-12h-7z"/>', send: '<path d="M4 12 20 4l-4 16-4.5-6.5z"/>', star: '<path d="m12 3 2.7 5.8 6.3.8-4.6 4.4 1.2 6.3L12 17.2l-5.6 3.1 1.2-6.3L3 9.6l6.3-.8z"/>',
  camera: '<path d="M4 8h4l1.5-3h5L16 8h4v11H4z"/><circle cx="12" cy="13" r="3.5"/>', chart: '<path d="M4 20V4M4 20h16M8 16v-4M12.500 16V8M17 16v-6"/>',
  euro: '<path d="M18 6.500A7 7 0 1 0 18 17.500M4 10.500h9M4 13.500h9"/>', dollar: '<path d="M16.500 7.500c-1-1.500-2.500-2-4.500-2-2.500 0-4.500 1-4.500 3.200 0 4.300 9 2.300 9 6.600 0 2.200-2 3.200-4.500 3.200-2 0-3.500-.5-4.500-2M12 3v18"/>',
  shield: '<path d="M12 3l8 3v6c0 5-3.500 8-8 9-4.500-1-8-4-8-9V6z"/><path d="m8.500 12 2.500 2.500 4.500-5"/>', store: '<path d="M4 9 5.500 4h13L20 9M5 11v9h14v-9M4 9c0 3.500 5.300 3.500 5.300 0 0 3.500 5.400 3.500 5.400 0 0 3.500 5.300 3.500 5.300 0"/>',
  phone: '<rect x="7" y="2.500" width="10" height="19" rx="2.500"/><path d="M11 18.500h2"/>', idea: '<path d="M9 18h6M10 21h4M8.500 15A6.500 6.500 0 1 1 15.500 15c-.6.500-.8 1-.8 2h-5.400c0-1-.2-1.500-.8-2z"/>',
};
const SOFT = 'color-mix(in srgb, var(--accent) 26%, #fff)', PALE = 'color-mix(in srgb, var(--accent) 12%, #f8f6f2)';
const tl = gsap.timeline({ paused: true });
const safe = text => String(text ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const icon = (name, size, width = 2) => `<svg class="icon" viewBox="0 0 24 24" width="${size}" height="${size}" style="stroke-width:${width}">${ICONS[name] || ICONS.spark}</svg>`;
/* an icon by name, or the person's own picture or logo */
const sign = (item, size, width) => item.image ? `<img src="${safe(item.image)}" style="width:${size * 1.5}px;height:${size * 1.5}px">` : icon(item.icon, size, width);
function add(parent, html) {
  const box = document.createElement('template');
  box.innerHTML = html.trim();
  const node = box.content.firstElementChild;
  parent.append(node);
  return node;
}
/* a video inside a card, or one still frame of a strip when `only` is given */
function film(parent, clip, w, h, style, t, end, only) {
  const node = add(parent, `<div class="clip" style="width:${w}px;height:${h}px;background-image:url(${clip.src});background-size:${clip.across * w}px ${clip.down * h}px;${style}"></div>`), go = { p: 0 };
  const show = n => { node.style.backgroundPosition = `${-(n % clip.across) * w}px ${-Math.floor(n / clip.across) * h}px`; };
  show(only ?? 0);
  if (only === undefined) tl.fromTo(go, { p: 0 }, { p: end - t, duration: end - t, ease: 'none', onUpdate: () => show(Math.floor(go.p * clip.rate + .001) % clip.count) }, t);
  return node;
}
/* shrink a line until it fits its width */
function fit(node, width) {
  let size = parseFloat(getComputedStyle(node).fontSize);
  const { width: before, flex } = node.style;
  node.style.width = 'max-content'; node.style.flex = 'none';
  while (node.offsetWidth > width && size > 20) node.style.fontSize = `${size -= 2}px`;
  node.style.width = before; node.style.flex = flex;
  return node;
}
const pop = (node, t, from = { scale: .4, opacity: 0 }, d = .34, ease = 'back.out(2)') =>
  tl.fromTo(node, from, { scale: 1, opacity: 1, x: 0, y: 0, rotation: 0, duration: d, ease }, t);
const ring = (parent, x, y, t, r = 160) => {
  const node = add(parent, `<div class="abs" style="left:${x - r}px;top:${y - r}px;width:${2 * r}px;height:${2 * r}px;border-radius:50%;border:8px solid var(--accent);opacity:0"></div>`);
  tl.fromTo(node, { scale: .8, opacity: .9 }, { scale: 2.1, opacity: 0, duration: .6, ease: 'power2.out', immediateRender: false }, t);
};
const shape = (parent, x, y, r, colour, t) => {
  const node = add(parent, `<div class="abs" style="left:${x - r}px;top:${y - r}px;width:${2 * r}px;height:${2 * r}px;border-radius:50%;background:${colour}"></div>`);
  tl.fromTo(node, { scale: 0 }, { scale: 1, duration: .55, ease: 'power3.out' }, t);
  tl.to(node, { y: -26, duration: 3.5, ease: 'sine.inOut' }, t + .55);
  return node;
};

const EFFECTS = {
  /* a pill with a number and a few words at the top */
  title({ e, front, t, end }) {
    const line = add(front, `<div class="abs mid" style="left:60px;right:60px;top:${e.y ?? 225}px"><div class="pill" style="font-size:54px;padding:15px 44px 15px ${e.number ? 15 : 44}px">${e.number ? `<span class="dot" style="width:82px;height:82px">${safe(e.number)}</span>` : ''}<span class="fit">${safe(e.text)}</span></div></div>`);
    fit(line.querySelector('.fit'), e.number ? 750 : 860);
    pop(line, t, { y: -70, scale: .7, opacity: 0 });
    tl.fromTo(line.firstElementChild, { rotation: -.8 }, { rotation: .8, duration: end - t, ease: 'sine.inOut' }, t);
  },
  /* one giant word, while the picture jumps closer */
  word({ e, front, t, end }) {
    const node = fit(add(front, `<div class="abs giant" style="left:60px;width:960px;top:${e.y ?? 1200}px;font-size:250px">${safe(e.text)}</div>`), 940);
    tl.fromTo(node, { scale: 2.3, opacity: 0, rotation: -7 }, { scale: 1, opacity: 1, rotation: -2.5, duration: .24, ease: 'power4.out' }, t + .06);
    tl.to(node, { rotation: 1.5, scale: 1.05, duration: end - t - .3, ease: 'sine.inOut' }, t + .3);
  },
  /* lines with a tick, and a round seal at the end */
  checklist({ e, front, t, at }) {
    const y = e.y ?? 1080;
    e.items.forEach((item, n) => {
      const row = add(front, `<div class="abs pill" style="left:60px;top:${y + n * 128}px;font-size:54px;padding:15px 44px 15px 17px"><span class="dot" style="width:78px;height:78px">${icon('check', 52, 3.4)}</span><span class="fit">${safe(item.text)}</span></div>`);
      fit(row.lastElementChild, e.seal ? 480 : 780);
      row.style.transformOrigin = '0 50%';
      pop(row, at(item, n), { x: -180, scale: .5, opacity: 0, rotation: -6 });
    });
    if (e.seal) {
      const s = at(e.seal, e.items.length), top = y + (e.items.length * 128 - 24) / 2;
      const seal = add(front, `<div class="abs dot" style="left:690px;top:${top - 160}px;width:320px;height:320px;border:11px solid #fff;flex-direction:column;gap:10px;box-shadow:0 20px 50px rgba(0,0,0,.3)">${icon(e.seal.icon || 'check', 130, 2)}<span class="heavy fit" style="font-size:46px">${safe(e.seal.text)}</span></div>`);
      fit(seal.lastElementChild, 250);
      tl.fromTo(seal, { scale: 0, rotation: -50 }, { scale: 1, rotation: -7, duration: .45, ease: 'back.out(2.2)' }, s);
      ring(front, 850, top, s + .05);
    }
  },
  /* a chat window: messages arrive one by one */
  chat({ e, front, t, at }) {
    const y = e.y ?? 1000, height = 500;
    const box = add(front, `<div class="card" style="left:80px;top:${y}px;width:920px;height:${height}px;overflow:hidden"><div class="row" style="height:112px;padding:0 34px;gap:20px;background:var(--accent);color:var(--on-accent);font-size:44px;font-weight:900;position:relative;z-index:2">${icon(e.icon || 'chat', 54)}<span class="fit">${safe(e.title)}</span></div></div>`);
    fit(box.querySelector('.fit'), 760);
    box.style.transformOrigin = '10% 100%';
    pop(box, t, { scale: .2, opacity: 0, y: 60 }, .42, 'back.out(1.5)');
    const shown = [];
    e.messages.forEach((m, n) => {
      const mine = m.from === 'me', s = at(m, n);
      const look = mine ? 'right:30px;background:var(--accent);color:var(--on-accent);border-bottom-right-radius:12px' : 'left:30px;background:#efeef1;border-bottom-left-radius:12px';
      const node = add(box, `<div class="abs" style="${look};bottom:28px;max-width:760px;padding:24px 34px;border-top-left-radius:40px;border-top-right-radius:40px;border-bottom-left-radius:${mine ? 40 : 12}px;border-bottom-right-radius:${mine ? 12 : 40}px;font-size:42px;line-height:1.18">${safe(m.text)}</div>`);
      if (mine) {
        const dots = add(box, `<div class="abs" style="right:30px;bottom:28px;padding:14px 34px;border-radius:40px;background:var(--accent);color:var(--on-accent);font-size:50px;letter-spacing:6px">•••</div>`);
        const start = Math.max(t + .3, s - .5);
        tl.fromTo(dots, { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: .15 }, start).to(dots, { opacity: 0, duration: .08 }, Math.max(start + .15, s - .06));
      }
      tl.fromTo(node, { y: 70, opacity: 0, scale: .9 }, { y: 0, opacity: 1, scale: 1, duration: .3, ease: 'back.out(1.5)' }, s);
      const step = node.offsetHeight + 20;
      shown.forEach(old => tl.to(old, { y: `-=${step}`, duration: .28, ease: 'power2.out' }, s));
      shown.push(node);
    });
  },
  /* phone notifications */
  notifications({ e, front, at }) {
    e.items.forEach((item, n) => {
      const node = add(front, `<div class="card row" style="left:70px;top:${(e.y ?? 1070) + n * 144}px;width:940px;height:126px;border-radius:38px;gap:24px;padding:0 30px 0 24px"><span class="dot" style="width:82px;height:82px;border-radius:24px;overflow:hidden${item.image ? ';background:#fff' : ''}">${sign(item, 46, 2.3)}</span><div style="flex:1;min-width:0"><div class="heavy fit" style="font-size:42px;line-height:1.15">${safe(item.title)}</div><div class="soft fit" style="font-size:33px;font-weight:600">${safe(item.text)}</div></div><span class="soft" style="font-size:28px">${safe(item.time)}</span></div>`);
      node.querySelectorAll('.fit').forEach(line => fit(line, item.time ? 650 : 740));
      pop(node, at(item, n), { y: -110, scale: .85, opacity: 0 }, .36, 'back.out(1.5)');
    });
  },
  /* a comment that types itself, and the message that answers it */
  comment({ e, front, t, end }) {
    const y = e.y ?? 1070, s = t + .35, text = String(e.text), d = Math.min(1.1, text.length * .07);
    const box = add(front, `<div class="card" style="left:80px;top:${y}px;width:920px;height:226px"><div class="abs dot" style="left:30px;top:32px;width:92px;height:92px">${icon('user', 54)}</div><div class="abs soft" style="left:148px;top:30px;font-size:33px">${safe(e.name)}</div><div class="abs heavy fit" style="left:148px;top:78px;font-size:70px;height:80px"></div><div class="abs" style="right:34px;top:62px;color:#ff3b5f">${icon('heart', 62, 2.4)}</div><div class="abs soft" style="left:148px;top:170px;font-size:29px">${safe(e.reply)}</div></div>`);
    pop(box, t, { y: 130, scale: .95, opacity: 0 }, .34, 'power3.out');
    const line = box.querySelector('.heavy'), count = { n: 0 };
    line.textContent = text; fit(line, 640); line.textContent = '';
    tl.fromTo(count, { n: 0 }, { n: text.length, duration: d, ease: 'none', onUpdate: () => { line.textContent = text.slice(0, Math.round(count.n)); } }, s);
    pop(box.querySelector('svg.icon[width="62"]'), s + d, { scale: 0, opacity: 0 }, .3, 'back.out(3)');
    if (e.message) {
      const node = add(front, `<div class="abs pill" style="left:170px;top:${y + 250}px;background:var(--ink);color:var(--on-ink);padding:18px 46px 18px 20px;font-size:42px"><span class="dot" style="width:84px;height:84px">${icon('send', 46)}</span><span class="fit">${safe(e.message)}</span></div>`);
      fit(node.lastElementChild, 640);
      pop(node, Math.min(end - .8, s + d + .35), { x: 700, opacity: 0 }, .42, 'back.out(1.2)');
    }
  },
  /* a proposal, and a tap on the button */
  approve({ e, front, t, end }) {
    const y = e.y ?? 1070, tap = e.at ?? t + (end - t) * .55;
    const box = add(front, `<div class="card" style="left:80px;top:${y}px;width:920px;padding:38px 42px 40px"><div class="row" style="gap:20px"><span class="dot" style="width:74px;height:74px">${icon(e.icon || 'spark', 44)}</span><span class="heavy fit" style="font-size:48px">${safe(e.title)}</span></div><div style="margin:24px 0 30px;font-size:40px;line-height:1.28;font-weight:600">${safe(e.text)}</div><div class="mid button" style="height:112px;border-radius:30px;background:var(--accent);color:var(--on-accent);font-size:46px;font-weight:900;position:relative"><span class="one">${safe(e.button)}</span><span class="two abs row" style="gap:16px">${icon('check', 54, 3.4)}${safe(e.done)}</span></div></div>`);
    fit(box.querySelector('.fit'), 720);
    pop(box, t, { y: 180, scale: .9, opacity: 0 }, .42, 'back.out(1.3)');
    const button = box.querySelector('.button');
    tl.fromTo(button, { scale: 1 }, { scale: .93, duration: .09, yoyo: true, repeat: 1 }, tap - .09);
    tl.to(box.querySelector('.one'), { opacity: 0, duration: .08 }, tap);
    pop(box.querySelector('.two'), tap + .06, { scale: .5, opacity: 0 });
    ring(front, 540, y + box.offsetHeight - 96, tap, 90);
  },
  /* a number that counts */
  number({ e, front, t, end }) {
    const y = e.y ?? 1060, from = e.from ?? 0, places = (String(e.to).split('.')[1] || '').length, d = Math.min(1.3, (end - t) * .5);
    const show = n => `${e.before ?? ''}${n.toFixed(places).replace('.', e.point ?? '.').replace(/\B(?=(\d{3})+(?!\d))/g, places ? '' : e.thousands ?? '')}${e.after ?? ''}`;
    const box = add(front, `<div class="card" style="left:100px;top:${y}px;width:880px;padding:46px 50px 48px;text-align:center"><div class="heavy fit" style="font-size:230px;line-height:.9;color:var(--accent-text)">${safe(show(Number(e.to)))}</div><div class="heavy" style="font-size:50px;margin-top:26px;line-height:1.12">${safe(e.text)}</div><div style="height:20px;border-radius:9px;background:${SOFT};margin-top:32px;overflow:hidden"><div class="bar" style="height:100%;border-radius:9px;background:var(--accent);transform-origin:0 50%"></div></div></div>`);
    const big = fit(box.querySelector('.fit'), 780), count = { n: from };
    pop(box, t, { y: 160, scale: .85, opacity: 0 }, .4, 'back.out(1.4)');
    tl.fromTo(count, { n: from }, { n: Number(e.to), duration: d, ease: 'power2.out', onUpdate: () => { big.textContent = show(count.n); } }, t + .25);
    tl.fromTo(box.querySelector('.bar'), { scaleX: 0 }, { scaleX: 1, duration: d, ease: 'power2.out' }, t + .25);
    tl.fromTo(big, { scale: 1 }, { scale: 1.07, duration: .12, yoyo: true, repeat: 1 }, t + .25 + d);
  },
  /* 2 to 4 square tiles with an icon, a logo or a photo */
  tiles({ e, front, t, end, at }) {
    const many = e.items.length, gap = 26, size = Math.min(300, (960 - gap * (many - 1)) / many), left = (1080 - many * size - gap * (many - 1)) / 2;
    e.items.forEach((item, n) => {
      const node = add(front, `<div class="card mid" style="left:${left + n * (size + gap)}px;top:${e.y ?? 1100}px;width:${size}px;height:${size * 1.06}px;flex-direction:column;gap:${size * .07}px;color:var(--accent-text)"><div class="mid" style="width:${size * .54}px;height:${size * .54}px;border-radius:30px;overflow:hidden;background:${item.image ? '#fff' : SOFT}">${item.clip ? '' : sign(item, size * .32)}</div><div class="heavy fit" style="font-size:42px;color:var(--ink)">${safe(item.text)}</div></div>`);
      fit(node.lastElementChild, size - 30);
      if (item.clip) film(node.firstElementChild, item.clip, size * .54, size * .96, '', t, end);
      pop(node, at(item, n), { y: 200, scale: .4, opacity: 0, rotation: n % 2 ? 14 : -14 }, .42);
      if (item.cross) {
        const s = (e.at ?? t + (end - t) * .6) + n * .08;
        const line = add(node, `<svg class="abs" style="left:0;top:0;overflow:visible" width="${size}" height="${size * 1.06}"><path d="M${size * .12} ${size * .9}L${size * .88} ${size * .16}" stroke="var(--ink)" stroke-width="18" stroke-linecap="round" fill="none" pathLength="1" stroke-dasharray="1"/></svg>`);
        tl.fromTo(line, { opacity: 0 }, { opacity: 1, duration: .02 }, s).fromTo(line.firstElementChild, { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: .22, ease: 'power2.inOut' }, s);
        tl.to([...node.children].slice(0, 2), { opacity: .35, filter: 'grayscale(1)', duration: .22 }, s).to(node, { scale: .93, duration: .22 }, s);
      }
    });
  },
  /* the old way is crossed out, the new one lands */
  versus({ e, front, t, end }) {
    const y = e.y ?? 1050, s = e.at ?? t + (end - t) * .45;
    const one = (side, top, style, name) => add(front, `<div class="card row" style="left:80px;top:${top}px;width:920px;min-height:200px;padding:32px 38px;gap:30px;${style}"><span class="dot" style="width:92px;height:92px;${name === 'cross' ? 'background:#e9e7ec;color:#77737f' : 'background:#fff;color:var(--accent-text)'}">${icon(name, 56, 3.2)}</span><div><div style="font-size:33px;opacity:.75">${safe(side.label)}</div><div class="line" style="font-size:47px;font-weight:900;line-height:1.14;margin-top:6px"><span style="background:linear-gradient(currentColor,currentColor) 0 54%/var(--cut,0%) 5px no-repeat;-webkit-box-decoration-break:clone">${safe(side.text)}</span></div></div></div>`);
    const before = one(e.before, y, '', 'cross'), after = one(e.after, y + 226, 'background:var(--accent);color:var(--on-accent)', 'check');
    pop(before, t, { x: -300, opacity: 0 }, .36, 'back.out(1.3)');
    tl.fromTo(before.querySelector('.line span'), { '--cut': '0%' }, { '--cut': '100%', duration: .3, ease: 'power2.inOut' }, s - .3);
    tl.to(before, { backgroundColor: '#dddbe0', scale: .95, duration: .3 }, s);
    pop(after, s, { y: 160, scale: .8, opacity: 0 }, .4);
  },
  /* a real screenshot floats in, and a marker goes around one part of it */
  screen({ e, front, t, end }) {
    const y = e.y ?? 1010, wide = e.width ?? 940, high = Math.min(e.height ?? 470, wide / e.ratio), w = high * e.ratio;
    const box = add(front, `<div class="abs" style="left:0;top:${y}px;width:1080px;perspective:1600px"><div class="tilt" style="position:relative;margin:auto;width:${w + 24}px;height:${high + 24}px;padding:12px;border-radius:34px;background:#fff;box-shadow:0 34px 80px rgba(8,10,20,.42)"><img src="${safe(e.image)}" style="width:${w}px;height:${high}px;border-radius:24px"></div></div>`), tilt = box.firstElementChild;
    tl.fromTo(tilt, { y: 300, rotationX: -38, rotationY: -24, scale: .6, opacity: 0 }, { y: 0, rotationX: 5, rotationY: -8, scale: 1, opacity: 1, duration: .6, ease: 'power3.out' }, t);
    tl.to(tilt, { rotationX: -2, rotationY: 6, scale: 1.03, duration: end - t - .6, ease: 'sine.inOut' }, t + .6);
    if (e.mark) {
      const [x, top, width, height] = e.mark.map(n => n / 100), s = e.at ?? t + 1;
      const node = add(tilt, `<svg class="abs" style="left:${12 + x * w - 12}px;top:${12 + top * high - 12}px;overflow:visible" width="${width * w + 24}" height="${height * high + 24}"><rect width="100%" height="100%" rx="20" fill="none" stroke="var(--accent)" stroke-width="10" pathLength="1" stroke-dasharray="1" /></svg>`);
      tl.fromTo(node.firstElementChild, { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: .5, ease: 'power2.inOut' }, s);
      tl.fromTo(node, { opacity: 0 }, { opacity: 1, duration: .05 }, s);
    }
  },
  /* a giant word behind the head */
  behind({ e, back, t, end }) {
    const node = fit(add(back, `<div class="abs heavy" style="left:20px;width:1040px;text-align:center;top:${e.y ?? 170}px;font-size:420px;white-space:nowrap;letter-spacing:-.06em;color:${e.colour || 'var(--accent)'};text-shadow:0 10px 40px rgba(0,0,0,.35)">${safe(e.text)}</div>`), 1040);
    tl.fromTo(node, { y: 420, scaleY: .7, opacity: 0 }, { y: 0, scaleY: 1, opacity: 1, duration: .45, ease: 'back.out(1.5)' }, t);
    tl.to(node, { scale: 1.06, duration: end - t - .45, ease: 'none' }, t + .45);
  },
  /* the person cut out of the room, on paper shapes */
  cutout({ e, back, front, t, end }) {
    const floor = add(back, `<div class="fill" style="background:${PALE}"></div>`);
    tl.fromTo(floor, { opacity: 0 }, { opacity: 1, duration: .16 }, t);
    shape(back, 540, 800, 480, 'var(--accent)', t + .06);
    shape(back, 950, 330, 170, SOFT, t + .16);
    shape(back, 70, 1330, 260, 'color-mix(in srgb, var(--ink) 16%, #fff)', t + .2);
    const wave = add(back, '<svg class="abs" style="left:560px;top:210px" width="330" height="60" fill="none" stroke="var(--ink)" stroke-width="9" stroke-linecap="round"><path pathLength="1" stroke-dasharray="1" d="M5 30q26-46 52 0t52 0 52 0 52 0 52 0 52 0"/></svg>');
    tl.fromTo(wave.firstElementChild, { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: .6 }, t + .3);
    const star = add(back, `<div class="abs" style="left:70px;top:480px;color:var(--ink)">${icon('star', 150, 1.4)}</div>`);
    pop(star, t + .35, { scale: 0, rotation: -120, opacity: 0 }, .5);
    if (e.text) EFFECTS.word({ e: { text: e.text, y: e.y ?? 1180 }, front, t: t + .12, end });
  },
  /* another background, opening from the head */
  backdrop({ e, back, front, t, end, at }) {
    const colours = ['var(--accent)', 'var(--ink)', SOFT];
    (e.items || [{}]).forEach((item, n) => {
      const s = n ? at(item, n) : t;
      const page = add(back, `<div class="fill" style="background:${item.colour || colours[n % 3]}">${item.background ? `<img src="${safe(item.background)}" style="width:100%;height:100%;object-fit:cover">` : ''}</div>`);
      tl.fromTo(page, { clipPath: 'circle(0px at 540px 700px)' }, { clipPath: 'circle(1500px at 540px 700px)', duration: .55, ease: 'power2.inOut' }, s);
      if (item.icon || item.image) [[70, 300, -14], [800, 250, 12], [30, 760, 8], [840, 700, -10]].forEach(([x, y, r], k) => {
        const node = add(page, `<div class="abs card mid" style="left:${x}px;top:${y}px;width:210px;height:210px;border-radius:50px;color:var(--accent-text);rotate:${r}deg">${sign(item, 110)}</div>`);
        pop(node, s + .25 + k * .07, { scale: 0, opacity: 0 }, .4);
        tl.to(node, { y: k % 2 ? 26 : -26, duration: Math.max(.5, end - s - .8), ease: 'sine.inOut' }, s + .8);
      });
      if (item.text) {
        const chip = add(front, `<div class="abs mid" style="left:60px;right:60px;top:${e.y ?? 1260}px"><div class="heavy fit" style="padding:28px 50px;border-radius:34px;background:var(--ink);color:var(--on-ink);font-size:64px;box-shadow:0 0 0 7px #fff,0 20px 46px rgba(0,0,0,.3)">${safe(item.text)}</div></div>`);
        fit(chip.firstElementChild, 950);
        pop(chip, s + .2, { y: 120, scale: .5, opacity: 0 });
        const next = e.items[n + 1];
        if (next) tl.to(chip, { opacity: 0, scale: .7, duration: .12 }, at(next, n + 1));
      }
    });
  },
  /* logos or icons circling the person, behind and in front */
  orbit({ e, back, front, t, end }) {
    const y = e.y ?? 990, rx = 430, ry = 190, size = 170, turns = (end - t) / (e.turn ?? 5);
    [back, front].forEach((layer, half) => {
      add(layer, `<svg class="abs line" style="left:0;top:0" width="1080" height="1920" fill="none" stroke="#fff" stroke-width="5" stroke-dasharray="4 18" stroke-linecap="round"><path d="M${540 - rx} ${y}A${rx} ${ry} 0 0 ${half ? 0 : 1} ${540 + rx} ${y}"/></svg>`);
      tl.fromTo(layer.querySelector(':scope > .line'), { opacity: 0 }, { opacity: .8, duration: .3 }, t);
      e.items.forEach((item, n) => {
        const w = item.clip ? 200 : size, h = item.clip ? 340 : size;
        const node = add(layer, `<div class="card mid" style="left:${540 - w / 2}px;top:${y - h / 2}px;width:${w}px;height:${h}px;border-radius:${item.clip ? 28 : 44}px;overflow:hidden;flex-direction:column;gap:8px;color:var(--accent-text)">${item.clip ? '' : sign(item, item.text ? 76 : 92)}${item.text ? `<span class="heavy fit" style="font-size:28px;color:var(--ink)">${safe(item.text)}</span>` : ''}</div>`);
        if (item.text) fit(node.lastElementChild, w - 16);
        if (item.clip) node.prepend(film(node, item.clip, item.text ? 160 : 184, item.text ? 270 : 324, 'border-radius:20px', t, end));
        const go = { p: 0 }, start = n / e.items.length * 2 * Math.PI;
        const place = () => {
          const a = start + go.p * turns * 2 * Math.PI, near = Math.sin(a), grow = Math.min(1, go.p * (end - t) / .4);
          gsap.set(node, { x: Math.cos(a) * rx * (.4 + .6 * grow), y: near * ry, scale: (1 + near * .22) * grow, zIndex: Math.round(near * 100) + 200, opacity: (near >= 0) === !!half ? 1 : 0 });
        };
        place();
        tl.fromTo(go, { p: 0 }, { p: 1, duration: end - t, ease: 'none', onUpdate: place }, t);
      });
    });
  },
  /* the video plays inside a phone, with labels around it */
  phone({ e, back, front, t, end, at, box }) {
    const page = add(back, `<div class="fill" style="background:${SOFT}"></div>`);
    tl.fromTo(page, { opacity: 0 }, { opacity: 1, duration: .1 }, t);
    if (!e.last) tl.to(page, { opacity: 0, duration: .05 }, end - .05);
    shape(page, 930, 330, 240, 'color-mix(in srgb, var(--accent) 60%, #fff)', t + .1);
    shape(page, 120, 1420, 300, 'color-mix(in srgb, var(--ink) 18%, #fff)', t + .15);
    const line = 22 / box.scale, frame = add(front, `<div class="abs" style="left:${-line}px;top:${-line}px;width:${1080 + 2 * line}px;height:${1920 + 2 * line}px;border:${line}px solid #101014;border-radius:${120 + line}px;box-shadow:0 60px 140px rgba(0,0,0,.25)"><div class="abs" style="left:50%;top:40px;width:300px;height:84px;margin-left:-150px;border-radius:50px;background:#101014"></div></div>`);
    frame.style.transformOrigin = `${line}px ${line}px`;
    const home = { x: box.x, y: box.y, scale: box.scale };
    tl.fromTo(frame, { x: 0, y: 0, scale: 1 }, { ...home, duration: .45, ease: 'power2.out' }, t);
    if (!e.last) tl.fromTo(frame, home, { x: 0, y: 0, scale: 1, duration: .3, ease: 'power2.in', immediateRender: false }, end - .3);
    [[60, 480, -8], [640, 640, 7], [50, 1010, 6], [650, 1190, -7]].slice(0, (e.items || []).length).forEach(([x, y, r], n) => {
      const item = e.items[n], node = add(front, `<div class="abs pill" style="${x < 500 ? `left:${x}px` : 'right:50px'};top:${y}px;padding:20px 34px 20px 26px;font-size:44px;rotate:${r}deg;${n % 2 ? 'background:var(--ink);color:var(--on-ink)' : ''}">${sign(item, 46, 2.3)}<span class="fit">${safe(item.text)}</span></div>`);
      fit(node.lastElementChild, 330);
      pop(node, Math.max(t + .45, at(item, n)), { scale: 0, opacity: 0 });
      if (!e.last) tl.to(node, { opacity: 0, scale: .6, duration: .14 }, end - .42);
    });
  },
  /* a picture takes the screen and the person stays in a circle */
  corner({ e, back, front, t, end, box }) {
    const page = add(back, `<div class="fill" style="background:${PALE}"></div>`), w = Math.min(960, (e.text ? 780 : 860) * e.ratio), h = w / e.ratio;
    tl.fromTo(page, { opacity: 0 }, { opacity: 1, duration: .1 }, t);
    if (!e.last) tl.to(page, { opacity: 0, duration: .05 }, end - .05);
    const picture = add(page, `<div class="card" style="left:${(1080 - w) / 2 - 12}px;top:${Math.max(e.text ? 350 : 230, 720 - h / 2)}px;padding:12px;border-radius:38px"><img src="${safe(e.image)}" style="width:${w}px;height:${h}px;border-radius:28px"></div>`);
    tl.fromTo(picture, { y: 240, opacity: 0, scale: .9 }, { y: 0, opacity: 1, scale: 1, duration: .5, ease: 'power3.out' }, t);
    tl.to(picture, { scale: 1.035, duration: end - t - .5, ease: 'none' }, t + .5);
    if (e.text) {
      const title = add(page, `<div class="abs heavy fit" style="left:60px;width:960px;text-align:center;top:${Math.max(e.text ? 350 : 230, 720 - h / 2) - 130}px;font-size:88px">${safe(e.text)}</div>`);
      fit(title, 940);
      pop(title, t + .15, { y: -60, scale: .8, opacity: 0 });
    }
    const circle = add(front, `<div class="abs" style="left:${box.x - 10}px;top:${box.y - 10}px;width:${box.size + 20}px;height:${box.size + 20}px;border-radius:50%;border:12px solid #fff;box-shadow:0 0 0 7px var(--accent)"></div>`);
    pop(circle, t + .3, { scale: 1.3, opacity: 0 }, .25, 'power2.out');
    if (!e.last) tl.to(circle, { opacity: 0, duration: .08 }, end - .34);
  },
  /* a magazine cover: the title goes behind the head */
  cover({ e, back, front, t, end }) {
    const colour = e.colour || '#fff', on = `color:${colour};text-shadow:0 4px 24px rgba(0,0,0,.45)`;
    const title = fit(add(back, `<div class="abs elegant" style="left:40px;width:1000px;text-align:center;top:${e.y ?? 70}px;font-size:430px;line-height:1;white-space:nowrap;${on}">${safe(e.text)}</div>`), 900);
    title.style.top = `${(e.y ?? 70) + (430 - parseFloat(getComputedStyle(title).fontSize)) * .45}px`;
    tl.fromTo(title, { opacity: 0, y: 90 }, { opacity: 1, y: 0, duration: .5, ease: 'power3.out' }, t);
    tl.fromTo(add(front, '<div class="abs" style="left:0;right:0;bottom:0;height:1000px;background:linear-gradient(transparent,rgba(8,9,14,.72) 45%)"></div>'), { opacity: 0 }, { opacity: 1, duration: .4 }, t);
    const frame = add(front, `<div class="abs" style="inset:44px;border:4px solid ${colour}"></div>`);
    tl.fromTo(frame, { clipPath: 'inset(0 0 100% 0)' }, { clipPath: 'inset(0 0 0% 0)', duration: .6, ease: 'power2.inOut' }, t);
    if (e.date) pop(add(front, `<div class="abs" style="right:84px;top:76px;font-size:34px;${on}">${safe(e.date)}</div>`), t + .3, { opacity: 0, y: -20 }, .3, 'power2.out');
    (e.items || []).slice(0, 3).forEach((item, n) => {
      const line = add(front, `<div class="abs" style="left:84px;top:${1130 + n * 118}px;width:560px;font-size:44px;line-height:1.12;${on}">${n ? '' : `<div style="width:90px;height:8px;margin-bottom:16px;background:${colour}"></div>`}<span class="${n ? '' : 'heavy'}">${safe(item.text)}</span></div>`);
      if (!n) line.style.top = '1096px';
      pop(line, item.at ?? t + .4 + n * .14, { opacity: 0, x: -60 }, .35, 'power3.out');
    });
    let x = 0;
    const bars = [3, 1, 2, 4, 1, 3, 1, 1, 4, 2, 1, 3, 2, 1, 4, 1, 2, 3, 1, 2].map((w, n) => { const bar = n % 2 ? '' : `<rect x="${x}" width="${w * 4}" height="92"/>`; x += w * 4; return bar; }).join('');
    pop(add(front, `<div class="abs" style="right:84px;top:1330px;padding:14px 16px;background:#fff"><svg width="${x}" height="92" fill="#111">${bars}</svg></div>`), t + .6, { opacity: 0, y: 40 }, .35, 'power3.out');
  },
  /* one big word after the other behind the person, each in its own letters */
  kinetic({ e, back, t, end, at }) {
    const room = add(back, `<div class="fill" style="background:var(--ink)"></div>`), looks = ['heavy', 'elegant', 'condensed', 'hand'];
    tl.fromTo(room, { opacity: 0 }, { opacity: e.dark ?? .55, duration: .2 }, t);
    e.items.forEach((item, n) => {
      const s = at(item, n), next = e.items[n + 1], stop = next ? at(next, n + 1) : end, name = item.style === 'clean' ? 'heavy' : item.style || looks[n % 4];
      const node = fit(add(back, `<div class="abs ${name}" style="left:30px;width:1020px;top:${e.y ?? 90}px;height:420px;line-height:420px;font-size:${name === 'condensed' ? 520 : 400}px;text-align:center;white-space:nowrap;color:${item.colour || (n % 2 ? '#fff' : 'var(--accent)')}">${safe(item.text)}</div>`), 1010);
      tl.fromTo(node, { opacity: 0, y: 130, scale: .8 }, { opacity: 1, y: 0, scale: 1, duration: .26, ease: 'back.out(1.6)' }, s);
      if (stop - s > .4) tl.to(node, { scale: 1.05, duration: stop - s - .3, ease: 'none' }, s + .26);
      if (next) tl.to(node, { opacity: 0, duration: .06 }, stop - .03);
    });
  },
  /* pictures, videos or icons in the top half, the person in the lower half */
  split({ e, back, front, t, end, at }) {
    add(back, `<div class="fill" style="background:${e.colour || PALE}"></div>`);
    const many = e.items.length, w = many === 1 ? 480 : many === 2 ? 390 : 306, h = e.items.some(i => i.clip || i.image) ? Math.min(640, w * 16 / 9) : w;
    if (e.text) pop(fit(add(front, `<div class="abs heavy" style="left:60px;width:960px;text-align:center;top:120px;font-size:76px;white-space:nowrap">${safe(e.text)}</div>`), 940), t, { y: -50, opacity: 0 }, .3);
    e.items.forEach((item, n) => {
      const node = add(front, `<div class="card mid" style="left:${(1080 - many * w - (many - 1) * 24) / 2 + n * (w + 24)}px;top:${(e.text ? 545 : 500) - h / 2}px;width:${w}px;height:${h}px;border-radius:36px;overflow:hidden;flex-direction:column;gap:26px;color:var(--accent-text)">${item.clip ? '' : item.image ? `<img src="${safe(item.image)}" style="width:${w}px;height:${h}px;object-fit:cover">` : icon(item.icon, w * .42)}${item.text ? `<span class="${item.clip || item.image ? 'abs' : ''} heavy fit" style="${item.clip || item.image ? 'bottom:22px;padding:14px 24px;border-radius:20px;background:#fff;' : ''}font-size:40px;color:var(--ink)">${safe(item.text)}</span>` : ''}</div>`);
      if (item.text) fit(node.lastElementChild, w - 40);
      if (item.clip) node.prepend(film(node, item.clip, w, w * 16 / 9, '', t, end));
      pop(node, at(item, n), { y: 260, scale: .7, opacity: 0, rotation: (n - (many - 1) / 2) * 8 }, .42, 'back.out(1.4)');
      tl.to(node, { y: n % 2 ? 12 : -12, duration: Math.max(.3, end - at(item, n) - .45), ease: 'sine.inOut' }, at(item, n) + .43);
    });
  },
  /* the video on an editor's timeline: the bad parts are cut out and the rest closes up */
  timeline({ e, front, t, end }) {
    const y = e.y ?? 1060, s = e.at ?? t + (end - t) * .45, wide = 856, one = wide / 8, bad = [2, 5];
    const page = add(front, `<div class="card" style="left:70px;top:${y}px;width:940px;height:400px;padding:0 42px;overflow:hidden;background:var(--ink);color:var(--on-ink)"><div class="row heavy" style="height:92px;gap:18px;font-size:40px">${icon('camera', 46)}<span class="fit">${safe(e.text)}</span></div></div>`);
    fit(page.querySelector('.fit'), 740);
    pop(page, t, { y: 200, scale: .9, opacity: 0 }, .4, 'back.out(1.3)');
    for (let n = 0; n < 8; n++) {
      const cut = bad.includes(n), left = 42 + n * one, move = -one * bad.filter(b => b < n).length;
      const part = add(page, `<div class="abs" style="left:${left}px;top:100px;width:${one - 5}px;height:258px"></div>`);
      film(part, e.frames, one - 5, (one - 5) * 16 / 9, 'border-radius:12px;height:158px', t, end, n % e.frames.count);
      const sound = add(part, `<div class="row" style="height:76px;margin-top:16px;gap:4px;padding:0 6px;border-radius:12px;background:rgba(255,255,255,.12)"></div>`);
      for (let k = 0; k < 11; k++) add(sound, `<i style="flex:1;border-radius:3px;background:var(--accent);height:${cut ? 6 : 16 + 44 * Math.abs(Math.sin(n * 2.3 + k * 1.7))}px"></i>`);
      if (cut) {
        const red = add(part, `<div class="abs mid" style="inset:0;border-radius:12px;background:rgba(214,48,49,.82);color:#fff">${icon('cross', 58, 3)}</div>`);
        tl.fromTo(red, { opacity: 0 }, { opacity: 1, duration: .15 }, s - .4).to(part, { opacity: 0, scaleY: 0, duration: .2, ease: 'power2.in' }, s);
      } else if (move) tl.to(part, { x: move, duration: .35, ease: 'power3.inOut' }, s + .16);
    }
    const head = add(page, `<div class="abs" style="left:40px;top:92px;width:7px;height:274px;border-radius:4px;background:#fff"></div>`);
    tl.fromTo(head, { x: 0 }, { x: wide * .74, duration: end - t - .2, ease: 'none' }, t + .2);
  },
  /* the plan of the video, scene by scene */
  storyboard({ e, front, t, at }) {
    const many = e.items.length, rows = Math.ceil(many / 3), y = e.y ?? 1010;
    const page = add(front, `<div class="card" style="left:60px;top:${y}px;width:960px;padding:26px 32px 28px"><div class="heavy fit" style="font-size:46px;margin-bottom:18px;height:50px">${safe(e.title)}</div><div class="grid" style="display:grid;grid-template-columns:repeat(3,1fr);gap:20px"></div></div>`), grid = page.lastElementChild;
    fit(page.firstElementChild, 890);
    e.items.forEach((item, n) => {
      const node = add(grid, `<div style="border-radius:24px;background:${PALE};padding:14px;height:${rows > 1 ? 178 : 300}px;overflow:hidden"><div class="shot" style="height:${rows > 1 ? 104 : 200}px;border-radius:16px;overflow:hidden;position:relative">${item.image ? `<img src="${safe(item.image)}" style="width:100%;height:100%;object-fit:cover">` : ''}<span class="abs dot" style="left:10px;top:10px;width:46px;height:46px;font-size:27px;font-weight:900;z-index:2">${n + 1}</span></div><div class="heavy fit" style="font-size:32px;margin-top:12px">${safe(item.text)}</div></div>`), shot = node.firstElementChild;
      fit(node.lastElementChild, 250);
      const wide = shot.offsetWidth;
      if (item.clip) film(shot, item.clip, wide, wide * 16 / 9, `margin-top:${rows > 1 ? -150 : -110}px`, t, t + .1, 0);
      else if (!item.image) film(shot, e.frames, wide, wide * 16 / 9, `margin-top:${rows > 1 ? -150 : -110}px`, t, t + .1, n % e.frames.count);
      pop(node, at(item, n), { y: 60, scale: .6, opacity: 0 }, .32, 'back.out(1.6)');
    });
    pop(page, t, { y: 220, scale: .9, opacity: 0 }, .4, 'back.out(1.2)');
  },
};

function build(data, layer) {
  const root = document.getElementById('root');
  for (const e of data.effects) {
    const scenes = ['back', 'front'].map(name => {
      const scene = add(root, '<div class="scene"></div>');
      scene.style.display = name === layer ? '' : 'none';
      if (name !== layer) { scene.style.display = 'block'; scene.style.opacity = 0; }  // measured, never seen
      return scene;
    });
    const t = e.at0, end = e.at0 + e.for, count = (e.items || e.messages || []).length;
    const at = (item, n) => item.at ?? t + .15 + n * Math.min(.9, (end - t) * .7 / Math.max(1, count));
    EFFECTS[e.effect]({ e, back: scenes[0], front: scenes[1], t, end, at, box: e.box });
    scenes.forEach((scene, n) => {
      const shown = layer === (n ? 'front' : 'back') ? 1 : 0;
      tl.fromTo(scene, { opacity: 0 }, { opacity: shown, duration: .001 }, t);
      if (e.last) return;
      if (!['phone', 'corner', 'split'].includes(e.effect)) tl.to(scene, { opacity: 0, duration: .16 }, end - .16);
      tl.to(scene, { opacity: 0, duration: .001 }, end - .002);
    });
  }
  window.__timelines = { main: tl };
}
