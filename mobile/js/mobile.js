(function () {
  'use strict';

  var drawer = document.getElementById('drawer');
  if (drawer) {
    function closeDrawer() {
      drawer.classList.remove('open');
      drawer.setAttribute('aria-hidden', 'true');
    }
    document.querySelectorAll('[data-drawer]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        drawer.classList.add('open');
        drawer.setAttribute('aria-hidden', 'false');
      });
    });
    document.querySelectorAll('[data-close]').forEach(function (btn) {
      btn.addEventListener('click', closeDrawer);
    });
  }

  var fixedHeader = document.getElementById('hdFix');
  var callBar = document.getElementById('bar');
  if (fixedHeader || callBar) {
    var lastY = window.pageYOffset || document.documentElement.scrollTop || 0;
    window.addEventListener('scroll', function () {
      var y = Math.max(0, window.pageYOffset || document.documentElement.scrollTop || 0);
      var dy = y - lastY;
      if (y <= 50 || dy > 4) {
        if (fixedHeader) fixedHeader.classList.remove('show');
        if (callBar) callBar.classList.remove('off');
      } else if (dy < -4) {
        if (fixedHeader) fixedHeader.classList.add('show');
        if (callBar) callBar.classList.add('off');
      }
      lastY = y;
    }, { passive: true });
  }

  var tabBtns = document.querySelectorAll('.ytabs .yt');
  var tabPanes = document.querySelectorAll('.ypane');
  if (!tabBtns.length || !tabPanes.length) return;
  for (var i = 0; i < tabBtns.length; i++) {
    tabBtns[i].addEventListener('click', function () {
      for (var j = 0; j < tabBtns.length; j++) tabBtns[j].className = 'yt';
      for (var k = 0; k < tabPanes.length; k++) tabPanes[k].className = 'ypane';
      this.className = 'yt on';
      var pane = document.getElementById('p-' + this.getAttribute('data-tab'));
      if (pane) pane.className = 'ypane on';
    });
  }
  var hash = location.hash.slice(1);
  if (hash) {
    for (var m = 0; m < tabBtns.length; m++) {
      if (tabBtns[m].getAttribute('data-tab') === hash) {
        tabBtns[m].click();
        break;
      }
    }
  }
})();
