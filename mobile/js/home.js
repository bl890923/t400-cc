(function () {
  'use strict';

  var slides = document.querySelectorAll('.slide');
  var dots = document.querySelectorAll('.dot');
  var cur = 0;
  var timer = null;

  function go(n) {
    if (!slides.length) return;
    cur = (n + slides.length) % slides.length;
    slides.forEach(function (s, i) { s.classList.toggle('on', i === cur); });
    dots.forEach(function (d, i) { d.classList.toggle('on', i === cur); });
  }
  function play() {
    clearInterval(timer);
    timer = setInterval(function () { go(cur + 1); }, 4500);
  }

  dots.forEach(function (d) {
    d.addEventListener('click', function () { go(+d.dataset.i); play(); });
  });

  var stage = document.querySelector('.stage');
  if (stage) {
    var sx = 0, sy = 0, st = 0;
    stage.addEventListener('touchstart', function (e) {
      sx = e.touches[0].clientX; sy = e.touches[0].clientY; st = Date.now();
    }, { passive: true });
    stage.addEventListener('touchend', function (e) {
      var dx = e.changedTouches[0].clientX - sx;
      var dy = e.changedTouches[0].clientY - sy;
      if (Date.now() - st > 900) return;
      if (Math.abs(dx) > 30 && Math.abs(dx) > Math.abs(dy) * 1.2) {
        go(cur + (dx < 0 ? 1 : -1)); play();
      }
    }, { passive: true });
    stage.addEventListener('touchmove', function (e) {
      var dx = e.touches[0].clientX - sx, dy = e.touches[0].clientY - sy;
      if (Math.abs(dx) > Math.abs(dy) && e.cancelable) e.preventDefault();
    }, { passive: false });

    var msx = 0, mdown = false;
    stage.addEventListener('pointerdown', function (e) {
      if (e.pointerType !== 'mouse') return;
      msx = e.clientX; mdown = true;
    });
    window.addEventListener('pointerup', function (e) {
      if (!mdown || e.pointerType !== 'mouse') return;
      mdown = false;
      var dx = e.clientX - msx;
      if (Math.abs(dx) > 40) { go(cur + (dx < 0 ? 1 : -1)); play(); }
    });
  }
  play();

  var inputs = Array.prototype.slice.call(document.querySelectorAll('.cells input'));
  inputs.forEach(function (inp, i) {
    inp.addEventListener('input', function () {
      inp.value = inp.value.replace(/[^0-9]/g, '').slice(-1);
      if (inp.value && i < inputs.length - 1) inputs[i + 1].focus();
    });
    inp.addEventListener('keydown', function (e) {
      if (e.key === 'Backspace' && inp.value === '' && i > 0) {
        e.preventDefault();
        inputs[i - 1].focus();
        inputs[i - 1].value = '';
      } else if (e.key === 'ArrowLeft' && inp.value === '' && i > 0) {
        e.preventDefault(); inputs[i - 1].focus();
      } else if (e.key === 'ArrowRight' && i < inputs.length - 1) {
        e.preventDefault(); inputs[i + 1].focus();
      }
    });
  });

  var gnMore = document.getElementById('gnMore');
  var gnToggle = document.getElementById('gnToggle');
  if (gnMore && gnToggle) {
    var gnLabel = gnToggle.innerHTML;
    gnToggle.addEventListener('click', function () {
      var isOpen = !gnMore.hasAttribute('hidden');
      if (isOpen) {
        gnMore.setAttribute('hidden', '');
        gnToggle.innerHTML = gnLabel;
        gnToggle.classList.remove('open');
      } else {
        gnMore.removeAttribute('hidden');
        gnToggle.innerHTML = '收起<i>▴</i>';
        gnToggle.classList.add('open');
      }
    });
  }

  var sheet = document.getElementById('sheet');
  document.querySelectorAll('.g4').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var nameNode = document.getElementById('shN');
      var priceNode = document.getElementById('shP');
      var descNode = document.getElementById('shD');
      if (!sheet || !nameNode || !priceNode || !descNode) return;
      nameNode.textContent = btn.dataset.n;
      priceNode.textContent = btn.dataset.p;
      descNode.textContent = btn.dataset.d;
      sheet.classList.add('open');
    });
  });
  document.querySelectorAll('[data-sclose]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      if (sheet) sheet.classList.remove('open');
    });
  });

  document.querySelectorAll('.tabs').forEach(function (box) {
    box.addEventListener('click', function (e) {
      var tab = e.target.closest('.tab');
      if (!tab) return;
      var group = box.dataset.g;
      box.querySelectorAll('.tab').forEach(function (x) { x.classList.toggle('on', x === tab); });
      document.querySelectorAll('.numbox').forEach(function (nb, i) {
        if (i !== +group) return;
        nb.querySelectorAll('.nlist').forEach(function (ul, j) {
          if (j === +tab.dataset.t) ul.removeAttribute('hidden');
          else ul.setAttribute('hidden', '');
        });
      });
    });
  });
})();
