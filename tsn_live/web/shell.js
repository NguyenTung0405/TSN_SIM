// Vỏ của trang TSN: nền sáng/tối, bật/tắt chú thích, liên kết về câu chuyện (chỉ khi chạy qua máy chủ).
(function () {
  'use strict';
  var root = document.documentElement;
  function get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function put(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* bỏ qua */ } }

  function setTheme(t, save) {
    root.setAttribute('data-theme', t);
    var b = document.getElementById('theme');
    if (b) { b.setAttribute('aria-pressed', String(t === 'dark')); b.querySelector('.lbl').textContent = t === 'dark' ? 'Nền tối' : 'Nền sáng'; }
    if (save) put('emit-theme', t);
  }
  setTheme(get('emit-theme') || (window.matchMedia && matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'), false);
  document.getElementById('theme').addEventListener('click', function () {
    setTheme(root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark', true);
  });

  function setNotes(on, save) {
    document.body.setAttribute('data-notes', on ? 'on' : 'off');
    var b = document.getElementById('notes');
    if (b) { b.setAttribute('aria-pressed', String(on)); b.querySelector('.lbl').textContent = on ? 'Chú thích: bật' : 'Chú thích: tắt'; }
    if (save) put('emit-notes', on ? 'on' : 'off');
  }
  setNotes(get('emit-notes') === 'on', false);
  document.getElementById('notes').addEventListener('click', function () {
    setNotes(document.body.getAttribute('data-notes') !== 'on', true);
  });

  /* Các tab bên phải: mỗi lúc chỉ hiện một phần, để radar là hình chính. */
  var tabs = Array.prototype.slice.call(document.querySelectorAll('#c-tabs [role="tab"]'));
  function selectTab(tab, focus) {
    tabs.forEach(function (t) {
      var on = t === tab;
      t.setAttribute('aria-selected', String(on)); t.tabIndex = on ? 0 : -1;
      var panel = document.getElementById(t.getAttribute('aria-controls'));
      if (panel) panel.hidden = !on;
    });
    if (focus) tab.focus();
  }
  tabs.forEach(function (tab, i) {
    tab.addEventListener('click', function () { selectTab(tab, false); });
    tab.addEventListener('keydown', function (ev) {
      var n = ev.key === 'ArrowRight' ? i + 1 : ev.key === 'ArrowLeft' ? i - 1 : ev.key === 'Home' ? 0 : ev.key === 'End' ? tabs.length - 1 : null;
      if (n === null) return;
      ev.preventDefault(); selectTab(tabs[(n + tabs.length) % tabs.length], true);
    });
  });

  if (location.protocol === 'file:') {           // bản mở trực tiếp không có máy chủ nên không có câu chuyện
    var acts = document.getElementById('acts'); if (acts) acts.hidden = true;
    var brand = document.getElementById('brand'); if (brand) brand.removeAttribute('href');
  }
})();
