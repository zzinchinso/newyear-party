/* 내리는 눈 -----------------------------------------------------------------
   밤하늘 위에 내리므로 테두리 없이 부드러운 점으로 떨어집니다. 일곱에 하나는
   가로등 빛을 받아 따뜻하게 보입니다. 화면 뒤에 깔리고 클릭을 가로채지 않습니다. */
(function () {
  'use strict';

  var canvas = document.getElementById('snow');
  if (!canvas || !canvas.getContext) return;

  var slow = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)');
  if (slow && slow.matches) return;          // 움직임을 줄여달라고 한 사람에게는 내리지 않습니다

  // 스타일시트가 늦게 오거나 캐시된 낡은 것이어도 제자리에 있도록 여기서 한 번 더 못 박습니다
  canvas.style.cssText =
    'position:fixed;top:0;left:0;width:100%;height:100%;pointer-events:none;z-index:0';
  ['main', '.foot'].forEach(function (sel) {
    var el = document.querySelector(sel);
    if (el) { el.style.position = 'relative'; el.style.zIndex = '1'; }
  });

  var ctx = canvas.getContext('2d');
  var flakes = [];
  var w = 0, h = 0, dpr = 1;
  var running = true;
  var last = 0;

  function sizeUp() {
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    w = canvas.clientWidth;
    h = canvas.clientHeight;
    canvas.width = Math.round(w * dpr);
    canvas.height = Math.round(h * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    // 화면이 넓을수록 조금 더, 좁은 화면에서는 적게
    var want = Math.round(Math.min(Math.max(w * h / 7200, 38), 120));
    while (flakes.length < want) flakes.push(born(true));
    if (flakes.length > want) flakes.length = want;
  }

  function born(anywhere) {
    var r = 0.7 + Math.random() * 1.7;
    return {
      x: Math.random() * w,
      y: anywhere ? Math.random() * h : -r - Math.random() * 40,
      r: r,
      fall: 10 + r * 11 + Math.random() * 14,       // 큰 송이가 조금 빨리
      sway: 5 + Math.random() * 15,                 // 좌우로 흔들리는 폭
      phase: Math.random() * Math.PI * 2,
      spin: 0.3 + Math.random() * 0.5,
      alpha: 0.3 + Math.random() * 0.5,
      warm: Math.random() < 0.14                    // 가로등 빛을 받은 송이
    };
  }

  function frame(now) {
    if (!running) return;
    var dt = Math.min((now - last) / 1000, 0.05);   // 탭을 다시 열었을 때 튀지 않게
    last = now;

    ctx.clearRect(0, 0, w, h);

    for (var i = 0; i < flakes.length; i++) {
      var f = flakes[i];
      f.y += f.fall * dt;
      f.phase += f.spin * dt;

      if (f.y > h + f.r) flakes[i] = born(false);

      ctx.globalAlpha = f.alpha;
      ctx.fillStyle = f.warm ? '#FFD9A0' : '#FFFFFF';
      ctx.beginPath();
      ctx.arc(f.x + Math.sin(f.phase) * f.sway, f.y, f.r, 0, 6.2832);
      ctx.fill();
    }

    ctx.globalAlpha = 1;
    requestAnimationFrame(frame);
  }

  function start() {
    if (running) return;
    running = true;
    last = performance.now();
    requestAnimationFrame(frame);
  }

  document.addEventListener('visibilitychange', function () {
    if (document.hidden) { running = false; } else { start(); }
  });

  var resizing;
  window.addEventListener('resize', function () {
    clearTimeout(resizing);
    resizing = setTimeout(sizeUp, 150);
  });

  sizeUp();
  last = performance.now();
  requestAnimationFrame(frame);
})();
