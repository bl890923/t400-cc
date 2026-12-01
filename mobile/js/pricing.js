(function () {
  'use strict';
  var grid = document.getElementById('gnGrid');
  var panel = document.getElementById('gPanel');
  var nameNode = document.getElementById('gpN');
  var priceNode = document.getElementById('gpP');
  var descNode = document.getElementById('gpD');
  var closeBtn = document.getElementById('gpX');
  var mask = document.getElementById('gpMask');
  if (!grid || !panel || !nameNode || !priceNode || !descNode) return;

  var tiles = grid.querySelectorAll('.g4');

  function close() {
    panel.hidden = true;
    panel.classList.remove('on');
    for (var i = 0; i < tiles.length; i++) tiles[i].className = 'g4';
  }

  function show(tile) {
    nameNode.textContent = tile.dataset.n || '';
    priceNode.textContent = tile.dataset.p || '';
    descNode.textContent = tile.dataset.d || '';
    panel.hidden = false;
    panel.classList.add('on');
  }

  for (var k = 0; k < tiles.length; k++) {
    tiles[k].addEventListener('click', function () {
      var wasOn = this.className.indexOf('on') > -1;
      for (var j = 0; j < tiles.length; j++) tiles[j].className = 'g4';
      if (wasOn) {
        close();
        return;
      }
      this.className = 'g4 on';
      show(this);
    });
  }

  if (closeBtn) closeBtn.addEventListener('click', close);
  if (mask) mask.addEventListener('click', close);
})();
