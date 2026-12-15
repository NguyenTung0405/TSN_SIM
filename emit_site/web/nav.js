/* Thanh trên chung cho các trang hồ sơ kỹ thuật (/lab, /story). Cùng bố cục và 6 chặng như câu chuyện;
   hai trang này chỉ có nền tối nên thanh dùng bảng màu tối. Chèn vào đầu <body>; không tải gì từ ngoài. */
(function () {
  'use strict';
  if (document.querySelector('.emit-nav')) return;
  var ACTS = ["Bài toán", "Cách xử lý", "So sánh", "Chứng minh", "Tái lập", "Tân Sơn Nhất"];
  var nav = document.createElement('nav');
  nav.className = 'emit-nav';
  nav.setAttribute('aria-label', 'Điều hướng E-MIT');
  var bar = document.createElement('div');
  bar.className = 'top';
  var brand = document.createElement('a');
  brand.className = 'brand'; brand.href = '/';
  brand.innerHTML = '<span class="logo" aria-hidden="true">\u2708</span><b>E-MIT</b>';
  bar.appendChild(brand);
  var acts = document.createElement('div');
  acts.className = 'acts';
  ACTS.forEach(function (name, k) {
    var a = document.createElement('a');
    a.className = 'act done'; a.href = '/#act-' + k;
    a.innerHTML = '<b>' + (k + 1) + '</b><span>' + name + '</span>';
    acts.appendChild(a);
  });
  bar.appendChild(acts);
  var tag = document.createElement('span');
  tag.className = 'tag';
  tag.textContent = 'Hồ sơ kỹ thuật';
  bar.appendChild(tag);
  nav.appendChild(bar);
  document.body.insertBefore(nav, document.body.firstChild);
})();
