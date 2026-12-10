/* AUTOLAB 汽配 v2 交互 */
(function () {
  'use strict';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var CFG = window.SITE_CONFIG || { whatsapp: '' };
  var PRODUCTS = window.PRODUCTS || {};
  var FITMENT = window.FITMENT || {};

  function waLink(text) {
    return 'https://wa.me/' + CFG.whatsapp + '?text=' + encodeURIComponent(text);
  }
  $$('[data-wa]').forEach(function (a) {
    a.href = waLink(a.getAttribute('data-wa'));
    a.target = '_blank';
  });

  /* nav */
  var nav = $('#nav');
  function onScroll() { if (nav) nav.classList.toggle('is-stuck', window.scrollY > 24); }
  window.addEventListener('scroll', onScroll, { passive: true }); onScroll();
  var burger = $('[data-burger]'), mobileMenu = $('[data-mobile-menu]');
  if (burger && mobileMenu) burger.addEventListener('click', function () {
    var open = mobileMenu.classList.toggle('is-open');
    burger.setAttribute('aria-expanded', open ? 'true' : 'false');
  });

  /* toast */
  var toastEl = $('#toast'), toastTimer;
  function toast(msg) {
    if (!toastEl) return;
    toastEl.textContent = msg; toastEl.classList.add('is-on');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { toastEl.classList.remove('is-on'); }, 2600);
  }

  /* hero video */
  var heroVideo = $('#heroVideo'), card = $('[data-video-card]'), playBtn = $('[data-play]'), progress = $('[data-progress]');
  if (heroVideo && playBtn) {
    playBtn.addEventListener('click', function () { heroVideo.play(); });
    heroVideo.addEventListener('play', function () { card.classList.add('is-playing'); });
    heroVideo.addEventListener('pause', function () { if (heroVideo.currentTime === 0 || heroVideo.ended) card.classList.remove('is-playing'); });
    heroVideo.addEventListener('timeupdate', function () {
      if (heroVideo.duration && progress) progress.style.width = (heroVideo.currentTime / heroVideo.duration * 100) + '%';
    });
    heroVideo.addEventListener('click', function () { heroVideo.paused ? heroVideo.play() : heroVideo.pause(); });
  }

  /* tutorial player */
  var video = $('#tutVideo');
  if (video) {
    var panel = $('[data-player]'), bigPlay = $('[data-big-play]'), toggleBtn = $('[data-toggle]'),
        track = $('[data-track]'), fill = $('[data-fill]'), timeEl = $('[data-time]'), icon = $('[data-icon]'),
        fsBtn = $('[data-fullscreen]'), chapters = [];
    try { chapters = JSON.parse(video.getAttribute('data-chapters') || '[]'); } catch (e) { chapters = []; }
    var PLAY = 'M8 5.5v13l11-6.5z', PAUSE = 'M7 5h3.6v14H7zM13.4 5H17v14h-3.6z';
    function fmt(t) { t = Math.max(0, Math.floor(t || 0)); return Math.floor(t / 60) + ':' + String(t % 60).padStart(2, '0'); }
    function setIcon(playing) { if (icon) icon.firstElementChild.setAttribute('d', playing ? PAUSE : PLAY); }
    function toggle() { video.paused ? video.play() : video.pause(); }
    if (toggleBtn) toggleBtn.addEventListener('click', toggle);
    if (bigPlay) bigPlay.addEventListener('click', toggle);
    video.addEventListener('click', toggle);
    video.addEventListener('play', function () { panel.classList.add('is-playing'); setIcon(true); });
    video.addEventListener('pause', function () { panel.classList.remove('is-playing'); setIcon(false); });
    video.addEventListener('loadedmetadata', function () { timeEl.textContent = '0:00 / ' + fmt(video.duration); });
    var chBtns = $$('[data-seek]');
    video.addEventListener('timeupdate', function () {
      if (!video.duration) return;
      fill.style.width = (video.currentTime / video.duration * 100) + '%';
      if (track) { track.setAttribute('aria-valuemin', '0'); track.setAttribute('aria-valuemax', String(Math.round(video.duration))); track.setAttribute('aria-valuenow', String(Math.round(video.currentTime))); }
      timeEl.textContent = fmt(video.currentTime) + ' / ' + fmt(video.duration);
      var idx = 0;
      chapters.forEach(function (t, i) { if (video.currentTime >= t - 0.15) idx = i; });
      chBtns.forEach(function (b, i) { b.classList.toggle('is-active', i === idx); });
    });
    function seekRatio(r) { if (video.duration) video.currentTime = Math.min(1, Math.max(0, r)) * video.duration; }
    if (track) {
      track.addEventListener('click', function (e) { var r = track.getBoundingClientRect(); seekRatio((e.clientX - r.left) / r.width); });
      track.addEventListener('keydown', function (e) {
        if (e.key === 'ArrowRight') { video.currentTime += 5; e.preventDefault(); }
        if (e.key === 'ArrowLeft') { video.currentTime -= 5; e.preventDefault(); }
      });
    }
    chBtns.forEach(function (b) {
      b.addEventListener('click', function () { video.currentTime = parseFloat(b.getAttribute('data-seek')); video.play(); });
    });
    if (fsBtn) fsBtn.addEventListener('click', function () {
      var frame = $('.player-frame');
      if (frame && frame.requestFullscreen) frame.requestFullscreen();
      else if (video.webkitEnterFullscreen) video.webkitEnterFullscreen();
    });
  }

  /* cart */
  var KEY = 'autolab_cart_v2';
  var cart = {};
  try { cart = JSON.parse(localStorage.getItem(KEY) || '{}'); } catch (e) { cart = {}; }
  Object.keys(cart).forEach(function (id) { if (!PRODUCTS[id]) delete cart[id]; });
  var drawer = $('[data-cart-drawer]'), mask = $('[data-cart-mask]'),
      itemsEl = $('[data-cart-items]'), emptyEl = $('[data-cart-empty]'),
      totalEl = $('[data-cart-total]'), form = $('[data-cart-form]');
  function cartCount() { return Object.keys(cart).reduce(function (s, id) { return s + cart[id]; }, 0); }
  function cartTotal() { return Object.keys(cart).reduce(function (s, id) { return s + PRODUCTS[id].price * cart[id]; }, 0); }
  function saveCart() { try { localStorage.setItem(KEY, JSON.stringify(cart)); } catch (e) {} }
  function renderCart() {
    $$('[data-cart-count]').forEach(function (el) { el.textContent = cartCount(); });
    if (!itemsEl) return;
    var ids = Object.keys(cart);
    emptyEl.style.display = ids.length ? 'none' : '';
    form.style.display = ids.length ? '' : 'none';
    itemsEl.innerHTML = ids.map(function (id) {
      var p = PRODUCTS[id];
      return '<div class="cart-item"><div><h4>' + p.name + '</h4>' +
        '<p class="ci-price">¥' + p.price.toLocaleString() + ' / ' + p.unit + '</p>' +
        '<div class="qty"><button type="button" data-qty="-1" data-id="' + id + '" aria-label="减少">−</button>' +
        '<span>' + cart[id] + '</span>' +
        '<button type="button" data-qty="1" data-id="' + id + '" aria-label="增加">+</button></div></div>' +
        '<button type="button" class="ci-remove" data-remove="' + id + '">移除</button></div>';
    }).join('');
    totalEl.textContent = '¥' + cartTotal().toLocaleString();
    $$('[data-qty]', itemsEl).forEach(function (b) {
      b.addEventListener('click', function () {
        var id = b.getAttribute('data-id');
        cart[id] += parseInt(b.getAttribute('data-qty'), 10);
        if (cart[id] <= 0) delete cart[id];
        saveCart(); renderCart();
      });
    });
    $$('[data-remove]', itemsEl).forEach(function (b) {
      b.addEventListener('click', function () { delete cart[b.getAttribute('data-remove')]; saveCart(); renderCart(); });
    });
  }
  function openCart() { if (drawer) { drawer.classList.add('is-open'); drawer.setAttribute('aria-hidden', 'false'); mask.hidden = false; } }
  function closeCart() { if (drawer) { drawer.classList.remove('is-open'); drawer.setAttribute('aria-hidden', 'true'); mask.hidden = true; } }
  $$('[data-open-cart]').forEach(function (b) { b.addEventListener('click', openCart); });
  $$('[data-close-cart]').forEach(function (b) { b.addEventListener('click', closeCart); });
  if (mask) mask.addEventListener('click', closeCart);
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') closeCart(); });
  $$('[data-add]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var id = btn.getAttribute('data-add');
      cart[id] = (cart[id] || 0) + 1;
      saveCart(); renderCart();
      btn.textContent = '已加入'; btn.classList.add('is-done');
      toast('已加入购物车：' + PRODUCTS[id].name);
      setTimeout(function () { btn.textContent = '加入购物车'; btn.classList.remove('is-done'); }, 1600);
    });
  });
  if (form) form.addEventListener('submit', function (e) {
    e.preventDefault();
    var fd = new FormData(form);
    var car = (fd.get('car') || '').trim(), name = (fd.get('name') || '').trim(),
        phone = (fd.get('phone') || '').trim(), addr = (fd.get('addr') || '').trim();
    if (!car) { toast('先填车型，客服要核对适配'); return; }
    if (!name || !phone || !addr) { toast('收货人、手机号、地址都要填'); return; }
    var lines = ['你好，我想下单：'];
    Object.keys(cart).forEach(function (id) {
      var p = PRODUCTS[id];
      lines.push('· ' + p.name + ' × ' + cart[id] + '（¥' + (p.price * cart[id]).toLocaleString() + '）');
    });
    lines.push('合计：¥' + cartTotal().toLocaleString() + '（运费待确认）');
    lines.push('车型：' + car);
    lines.push('收货：' + name + ' ' + phone);
    lines.push('地址：' + addr);
    lines.push('请先帮我核对适配和库存，确认后再发付款方式。');
    window.open(waLink(lines.join('\n')), '_blank');
  });
  renderCart();

  /* shop filters */
  var grid = $('[data-product-grid]');
  if (grid) {
    var search = $('[data-shop-search]'), countEl = $('[data-shop-count]'), noneEl = $('[data-shop-none]');
    var curCat = '全部', curDiff = '全部难度';
    function applyFilter() {
      var q = (search.value || '').trim().toLowerCase(), shown = 0;
      $$('[data-product-card]', grid).forEach(function (card) {
        var ok = (curCat === '全部' || card.getAttribute('data-cat') === curCat) &&
                 (curDiff === '全部难度' || card.getAttribute('data-difficulty') === curDiff) &&
                 (!q || card.getAttribute('data-name').toLowerCase().indexOf(q) > -1 || card.textContent.toLowerCase().indexOf(q) > -1);
        card.style.display = ok ? '' : 'none';
        if (ok) shown++;
      });
      countEl.textContent = '共 ' + shown + ' 件配件';
      noneEl.hidden = shown > 0;
    }
    $$('[data-filter-cat]').forEach(function (b) {
      b.addEventListener('click', function () {
        curCat = b.getAttribute('data-filter-cat');
        $$('[data-filter-cat]').forEach(function (x) { x.classList.toggle('is-on', x === b); });
        applyFilter();
      });
    });
    $$('[data-filter-diff]').forEach(function (b) {
      b.addEventListener('click', function () {
        curDiff = b.getAttribute('data-filter-diff');
        $$('[data-filter-diff]').forEach(function (x) { x.classList.toggle('is-on', x === b); });
        applyFilter();
      });
    });
    search.addEventListener('input', applyFilter);
    applyFilter();
  }

  /* fitment */
  var fitBrand = $('#fitBrand'), fitModel = $('#fitModel'), fitYear = $('#fitYear'),
      fitForm = $('#fitForm'), fitResult = $('#fitResult');
  if (fitBrand) {
    var YEARS = ['2026', '2025', '2024', '2023', '2022', '2021 及更早'];
    fitYear.innerHTML = '<option value="">选择年款</option>' + YEARS.map(function (y) { return '<option>' + y + '</option>'; }).join('');
    fitBrand.addEventListener('change', function () {
      var models = Object.keys(FITMENT[fitBrand.value] || {});
      fitModel.innerHTML = '<option value="">选择车系</option>' + models.map(function (m) { return '<option>' + m + '</option>'; }).join('');
    });
    fitForm.addEventListener('submit', function (e) {
      e.preventDefault();
      if (!fitBrand.value || !fitModel.value) { fitResult.innerHTML = '请先选择品牌与车系。'; return; }
      var spec = (FITMENT[fitBrand.value] || {})[fitModel.value];
      if (!spec) { fitResult.innerHTML = '这个车型暂时没有演示数据，把车型发客服人工核对。'; return; }
      var y = fitYear.value || '年款未选';
      fitResult.innerHTML = '<strong>' + fitBrand.value + ' ' + fitModel.value + '（' + y + '）</strong> 常用规格（演示数据，下单前人工复核）：' +
        '<table><tr><td>轮胎规格</td><td>' + spec[0] + '</td></tr>' +
        '<tr><td>机油粘度</td><td>' + spec[1] + '</td></tr>' +
        '<tr><td>雨刮长度</td><td>' + spec[2] + '</td></tr></table>' +
        '<p style="margin-top:10px">刹车片与滤芯按年款和发动机匹配，<a style="color:#fff;text-decoration:underline" target="_blank" href="' +
        waLink('你好，我的车是' + fitBrand.value + fitModel.value + ' ' + y + '，想核对刹车片和滤芯适配') + '">发车型给客服核对 →</a></p>';
      toast('已显示适配规格');
    });
  }

  /* reveal */
  var targets = $$('.section-head, .video-card, .lesson, .product, .service-item, .symptom, .step, .side-card');
  targets.forEach(function (el) { el.classList.add('reveal'); });
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('is-in'); io.unobserve(en.target); } });
    }, { threshold: 0.1, rootMargin: '0px 0px -30px 0px' });
    targets.forEach(function (el) { io.observe(el); });
  } else targets.forEach(function (el) { el.classList.add('is-in'); });
})();
