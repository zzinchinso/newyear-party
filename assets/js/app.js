/* Mysterious New Year Party — 대기 신청서 ------------------------------- */
(function () {
  'use strict';

  var CFG = window.PARTY || {};
  var $  = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* ── 남은 날 (서울 날짜 기준) ──────────────────────────── */
  function seoulDay(date) {
    try {
      return new Intl.DateTimeFormat('en-CA', {
        timeZone: 'Asia/Seoul', year: 'numeric', month: '2-digit', day: '2-digit'
      }).format(date);
    } catch (e) {
      return date.toISOString().slice(0, 10);
    }
  }

  function daysUntil(iso) {
    var here = Date.parse(seoulDay(new Date()) + 'T00:00:00Z');
    var there = Date.parse(seoulDay(new Date(iso)) + 'T00:00:00Z');
    return Math.round((there - here) / 864e5);
  }

  /* ── 적는 칸 다듬기 ────────────────────────────────────── */
  function formatPhone(v) {
    var n = v.replace(/\D/g, '').slice(0, 11);
    if (n.length < 4) return n;
    if (n.length < 8) return n.slice(0, 3) + '-' + n.slice(3);
    return n.slice(0, 3) + '-' + n.slice(3, 7) + '-' + n.slice(7);
  }

  $$('input[type="tel"]').forEach(function (el) {
    el.addEventListener('input', function () {
      var at = el.selectionStart === el.value.length;
      el.value = formatPhone(el.value);
      if (at) el.setSelectionRange(el.value.length, el.value.length);
      clearError(el.name);
    });
  });

  var mbti = $('#mbti');
  if (mbti) {
    mbti.addEventListener('input', function () {
      mbti.value = mbti.value.replace(/[^a-zA-Z]/g, '').toUpperCase().slice(0, 4);
      clearError('mbti');
    });
  }

  var insta = $('#insta');
  if (insta) {
    insta.addEventListener('input', function () {
      insta.value = insta.value.replace(/^@+/, '').replace(/\s+/g, '');
    });
  }

  var about = $('#about');
  var aboutCount = $('[data-count-for="about"]');
  if (about && aboutCount) {
    var tick = function () { aboutCount.textContent = String(about.value.length); };
    about.addEventListener('input', function () { tick(); clearError('about'); });
    tick();
  }

  $$('.input').forEach(function (el) {
    el.addEventListener('input', function () { clearError(el.name); });
  });
  $$('.choice input').forEach(function (el) {
    el.addEventListener('change', function () { clearError(el.name); });
  });

  /* ── 사진 (최대 3장) ──────────────────────────────────── */
  var MAX_SHOTS = 3;
  var photoInput = $('#photo');
  var drop  = $('#drop');
  var shots = $('#shots');
  var picked = [];                   // [{ name, type, dataURL }]
  var MAX_RAW = 20 * 1024 * 1024;

  function readFile(file) {
    return new Promise(function (res, rej) {
      var r = new FileReader();
      r.onload = function () { res(r.result); };
      r.onerror = function () { rej(new Error('read')); };
      r.readAsDataURL(file);
    });
  }

  function shrink(dataURL) {
    return new Promise(function (res) {
      var img = new Image();
      img.onload = function () {
        var max = 1400;
        var w = img.naturalWidth, h = img.naturalHeight;
        if (!w || !h) return res(null);
        var scale = Math.min(1, max / Math.max(w, h));
        var cw = Math.round(w * scale), ch = Math.round(h * scale);
        try {
          var c = document.createElement('canvas');
          c.width = cw; c.height = ch;
          c.getContext('2d').drawImage(img, 0, 0, cw, ch);
          var out = c.toDataURL('image/jpeg', 0.86);
          res(out && out.length > 32 ? out : null);
        } catch (e) { res(null); }
      };
      img.onerror = function () { res(null); };
      img.src = dataURL;
    });
  }

  function paintShots() {
    shots.innerHTML = '';
    picked.forEach(function (shot, i) {
      var li = document.createElement('li');
      li.className = 'shot';

      var img = document.createElement('img');
      img.className = 'shot__img';
      img.src = shot.dataURL;
      img.alt = '고른 사진 ' + (i + 1);

      var meta = document.createElement('div');
      meta.className = 'shot__meta';

      var name = document.createElement('span');
      name.className = 'shot__name';
      name.textContent = shot.name;

      var out = document.createElement('button');
      out.className = 'shot__drop';
      out.type = 'button';
      out.textContent = '빼기';
      out.addEventListener('click', function () {
        picked.splice(i, 1);
        paintShots();
        clearError('photo');
      });

      meta.appendChild(name); meta.appendChild(out);
      li.appendChild(img); li.appendChild(meta);
      shots.appendChild(li);
    });

    shots.hidden = picked.length === 0;
    drop.hidden = picked.length >= MAX_SHOTS;
    $('.drop__text').textContent = picked.length ? '사진 더 고르기' : '사진 고르기';
    if (photoInput) photoInput.value = '';   // 같은 파일을 다시 고를 수 있게
  }

  async function takeFiles(list) {
    clearError('photo');
    var files = Array.prototype.slice.call(list || []);
    if (!files.length) return;

    var room = MAX_SHOTS - picked.length;
    if (files.length > room) {
      setError('photo', '사진은 ' + MAX_SHOTS + '장까지 올릴 수 있어요. 앞의 ' + room + '장만 담았습니다.');
      files = files.slice(0, room);
    }

    for (var i = 0; i < files.length; i++) {
      var file = files[i];
      if (!/^image\//.test(file.type) && !/\.(jpe?g|png|heic|heif|webp)$/i.test(file.name)) {
        setError('photo', '사진 파일만 올릴 수 있어요.');
        continue;
      }
      if (file.size > MAX_RAW) {
        setError('photo', '사진 하나가 너무 큽니다. 20MB 아래로 줄여서 올려주세요.');
        continue;
      }
      try {
        var raw = await readFile(file);
        var small = await shrink(raw);
        var use = small || raw;
        if (use.length > 7 * 1024 * 1024) {
          setError('photo', '사진 용량이 커서 보낼 수 없어요. 다른 사진으로 올려주세요.');
          continue;
        }
        picked.push({ name: file.name, type: small ? 'image/jpeg' : (file.type || 'image/jpeg'), dataURL: use });
      } catch (e) {
        setError('photo', '사진을 읽지 못했어요. 다른 사진으로 다시 시도해 주세요.');
      }
    }
    paintShots();
  }

  if (photoInput) {
    photoInput.addEventListener('change', function () { takeFiles(photoInput.files); });
  }

  if (drop) {
    ['dragenter', 'dragover'].forEach(function (t) {
      drop.addEventListener(t, function (e) { e.preventDefault(); drop.classList.add('is-over'); });
    });
    ['dragleave', 'drop'].forEach(function (t) {
      drop.addEventListener(t, function (e) { e.preventDefault(); drop.classList.remove('is-over'); });
    });
    drop.addEventListener('drop', function (e) {
      if (e.dataTransfer && e.dataTransfer.files) takeFiles(e.dataTransfer.files);
    });
  }

  /* ── 비어 있는 곳 알려주기 ─────────────────────────────── */
  function setError(name, msg) {
    var box = $('[data-err-for="' + name + '"]');
    if (box) { box.textContent = msg; box.classList.add('is-on'); }
    var input = $('#' + name) || document.getElementsByName(name)[0];
    if (input && input.classList.contains('input')) input.classList.add('is-bad');
    var group = input && input.closest ? input.closest('fieldset') : null;
    if (group) { var cs = $('.choices', group); if (cs) cs.classList.add('is-bad'); }
    return false;
  }

  function clearError(name) {
    if (!name) return;
    var box = $('[data-err-for="' + name + '"]');
    if (box) { box.textContent = ''; box.classList.remove('is-on'); }
    var input = $('#' + name) || document.getElementsByName(name)[0];
    if (input && input.classList && input.classList.contains('input')) input.classList.remove('is-bad');
    var group = input && input.closest ? input.closest('fieldset') : null;
    if (group) { var cs = $('.choices', group); if (cs) cs.classList.remove('is-bad'); }
  }

  var RULES = [
    ['name',   function (v) { return v.length >= 2 ? '' : '성함을 적어주세요.'; }],
    ['gender', function (v) { return v ? '' : '성별을 골라주세요.'; }],
    ['height', function (v) { return /\d{2,3}/.test(v) ? '' : '키를 적어주세요. 예) 165cm'; }],
    ['age',    function (v) { return v.length >= 2 ? '' : '나이를 적어주세요. 예) 97년생'; }],
    ['job',    function (v) { return v.length >= 2 ? '' : '하시는 일을 적어주세요.'; }],
    ['edu',    function (v) { return v.length >= 2 ? '' : '최종 학력을 적어주세요.'; }],
    ['mbti',   function (v) { return /^[A-Z]{4}$/.test(v) ? '' : 'MBTI 네 글자를 적어주세요. 예) ENFP'; }],
    ['about',  function (v) { return v.length >= 10 ? '' : '자기소개와 이상형을 열 글자 이상 적어주세요.'; }],
    ['phone',  function (v) { return /^01\d-\d{3,4}-\d{4}$/.test(v) ? '' : '핸드폰 번호를 정확히 적어주세요. 예) 010-1234-5678'; }]
  ];

  function valueOf(name) {
    var nodes = document.getElementsByName(name);
    if (!nodes.length) return '';
    if (nodes[0].type === 'radio') {
      for (var i = 0; i < nodes.length; i++) if (nodes[i].checked) return nodes[i].value;
      return '';
    }
    return (nodes[0].value || '').trim();
  }

  function check() {
    var firstBad = null;
    RULES.forEach(function (r) {
      var msg = r[1](valueOf(r[0]));
      if (msg) {
        setError(r[0], msg);
        if (!firstBad) firstBad = r[0];
      } else {
        clearError(r[0]);
      }
    });
    return firstBad;
  }

  /* ── 보내기 ────────────────────────────────────────────── */
  var form = $('#form');
  var send = $('#send');
  var label = $('.send__label');
  var formerr = $('#formerr');

  function say(msg) {
    if (!formerr) return;
    if (!msg) { formerr.hidden = true; formerr.textContent = ''; return; }
    formerr.textContent = msg;
    formerr.hidden = false;
  }

  function payload() {
    return {
      name:     valueOf('name'),
      gender:   valueOf('gender'),
      height:   valueOf('height'),
      age:      valueOf('age'),
      job:      valueOf('job'),
      edu:      valueOf('edu'),
      about:    valueOf('about'),
      mbti:     valueOf('mbti'),
      phone:    valueOf('phone'),
      insta:    valueOf('insta'),
      referrer: valueOf('referrer'),
      source:   valueOf('source'),
      photos:   picked.map(function (p) { return { name: p.name, type: p.type, dataURL: p.dataURL }; }),
      sentAt:   new Date().toISOString()
    };
  }

  function finish() {
    var apply = $('#apply');
    var done = $('#done');
    var tail = $('#doneTail');
    if (tail) tail.textContent = valueOf('phone') + '로';
    if (apply) apply.hidden = true;
    $$('.invite, .wait, .note, .reassure').forEach(function (el) { el.hidden = true; });
    if (done) {
      done.hidden = false;
      done.scrollIntoView({ block: 'start', behavior: 'smooth' });
      done.setAttribute('tabindex', '-1');
      done.focus({ preventScroll: true });
    }
    try { sessionStorage.setItem('party-sent', '1'); } catch (e) {}
  }

  if (form) {
    form.addEventListener('submit', async function (e) {
      e.preventDefault();
      say('');

      var bad = check();
      if (bad) {
        say('아직 비어 있는 칸이 있어요. 빨갛게 표시된 곳을 채워주세요.');
        var el = $('#' + bad) || document.getElementsByName(bad)[0];
        if (el) {
          var target = el.closest('.field') || el;
          target.scrollIntoView({ block: 'center', behavior: 'smooth' });
          if (el.focus) setTimeout(function () { el.focus({ preventScroll: true }); }, 320);
        }
        return;
      }

      if (!CFG.endpoint || /__APPS_SCRIPT_URL__/.test(CFG.endpoint)) {
        say('대기 신청서를 받을 주소가 아직 연결되지 않았습니다. 운영진에게 알려주세요.');
        return;
      }

      send.disabled = true;
      label.textContent = '보내는 중…';

      try {
        var res = await fetch(CFG.endpoint, {
          method: 'POST',
          body: JSON.stringify(payload())    // 단순 요청이라 preflight 없이 나갑니다
        });
        var out = null;
        try { out = await res.json(); } catch (err) {}

        if (res.ok && out && out.ok) {
          finish();
          return;
        }
        throw new Error((out && out.error) || ('HTTP ' + res.status));
      } catch (err) {
        send.disabled = false;
        label.textContent = '다시 보내기';
        say('대기 신청서를 보내지 못했어요. 인터넷 연결을 확인하고 한 번 더 눌러주세요. 계속 안 되면 인스타그램 @' +
            (CFG.instagram || 'zzinchinso.official') + ' 으로 DM 주세요.');
      }
    });
  }

})();
