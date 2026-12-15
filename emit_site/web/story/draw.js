// Công cụ vẽ SVG nhỏ, không phụ thuộc thư viện.
const NS = 'http://www.w3.org/2000/svg';

export function el(tag, attrs = {}, ...kids) {
  const e = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v === null || v === undefined || v === false) continue;
    if (k === 'class') e.setAttribute('class', v);
    else if (k === 'text') e.textContent = v;
    else e.setAttribute(k, v);
  }
  for (const kid of kids.flat()) if (kid) e.appendChild(kid);
  return e;
}

export function html(tag, attrs = {}, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v === null || v === undefined || v === false) continue;
    if (k === 'class') e.className = v;
    else if (k === 'text') e.textContent = v;
    else if (k.startsWith('on')) e.addEventListener(k.slice(2), v);
    else e.setAttribute(k, v === true ? '' : v);
  }
  for (const kid of kids.flat()) if (kid !== null && kid !== undefined) e.append(kid);
  return e;
}

export const W = 960, H = 440;

export function canvas(label) {
  const svg = el('svg', { viewBox: `0 0 ${W} ${H}`, role: 'img', 'aria-label': label, class: 'canvas' });
  // Máy bay nhìn từ trên xuống, mũi hướng sang phải. Một ký hiệu dùng chung cho mọi màn.
  svg.appendChild(el('defs', {},
    el('symbol', { id: 'plane', viewBox: '0 0 32 32' },
      el('path', { d: 'M31 16 C31 17 30 17.6 28.5 17.9 L21 18.6 L13.5 28.5 C13.2 28.9 12.7 29 12.2 29 L9.6 29 L13.4 18.9 L6.3 19.4 L3.4 22.4 L1.2 22.4 L3 16 L1.2 9.6 L3.4 9.6 L6.3 12.6 L13.4 13.1 L9.6 3 L12.2 3 C12.7 3 13.2 3.1 13.5 3.5 L21 13.4 L28.5 14.1 C30 14.4 31 15 31 16 Z', fill: 'currentColor' }))));
  return svg;
}

export function plane(x, y, size, cls, title) {
  const g = el('g', { class: 'plane ' + (cls || '') });
  g.style.transform = `translate(${x - size / 2}px, ${y - size / 2}px)`;
  g.appendChild(el('use', { href: '#plane', width: size, height: size }));
  if (title) g.appendChild(el('title', { text: title }));
  return g;
}

export const reduced = () =>
  window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
