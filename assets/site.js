/* AUTOLAB 汽配 — 交互脚本 */
(function () {
  'use strict';

  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* ---------- 顶部导航吸顶 ---------- */
  var nav = $('#nav');
  var onScroll = function () {
    nav.classList.toggle('is-stuck', window.scrollY > 24);
  };
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  /* ---------- toast ---------- */
  var toastEl = $('#toast');
  var toastTimer;
  function toast(msg) {
    toastEl.textContent = msg;
    toastEl.classList.add('is-on');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { toastEl.classList.remove('is-on'); }, 2600);
  }

  /* ---------- 首屏播放器 ---------- */
  var card = $('[data-video-card]');
  var heroVideo = $('#heroVideo');
  var progress = $('[data-progress]');
  var playBtn = $('[data-play]');

  if (heroVideo && playBtn) {
    playBtn.addEventListener('click', function () {
      heroVideo.play();
    });
    heroVideo.addEventListener('play', function () { card.classList.add('is-playing'); });
    heroVideo.addEventListener('pause', function () {
      if (heroVideo.currentTime === 0 || heroVideo.ended) card.classList.remove('is-playing');
    });
    heroVideo.addEventListener('timeupdate', function () {
      if (!heroVideo.duration) return;
      progress.style.width = (heroVideo.currentTime / heroVideo.duration) * 100 + '%';
    });
    heroVideo.addEventListener('click', function () {
      if (heroVideo.paused) heroVideo.play(); else heroVideo.pause();
    });
  }

  /* ---------- 主播放器控制条 ---------- */
  var mainVideo0 = $('#mainVideo');
  var mainVideo = mainVideo0;
  var panel = $('.player-panel');
  var bigPlay = $('[data-big-play]');
  var toggleBtn = $('[data-toggle]');
  var track = $('[data-track]');
  var fill = $('[data-fill]');
  var timeEl = $('[data-time]');
  var PLAY_ICON = 'M8 5.5v13l11-6.5z';
  var PAUSE_ICON = 'M7 5h3.6v14H7zM13.4 5H17v14h-3.6z';

  if (mainVideo && toggleBtn) {
    var icon = $('[data-icon]');
    var setIcon = function (playing) {
      var path = icon.firstElementChild;
      path.setAttribute('d', playing ? PAUSE_ICON : PLAY_ICON);
      icon.style.marginLeft = playing ? '0' : '3px';
    };
    var toggle = function () {
      if (mainVideo.paused) mainVideo.play(); else mainVideo.pause();
    };
    toggleBtn.addEventListener('click', toggle);
    if (bigPlay) bigPlay.addEventListener('click', toggle);
    mainVideo.addEventListener('click', toggle);
    mainVideo.addEventListener('play', function () {
      panel.classList.add('is-playing'); setIcon(true);
    });
    mainVideo.addEventListener('pause', function () {
      panel.classList.remove('is-playing'); setIcon(false);
    });
    mainVideo.addEventListener('timeupdate', function () {
      if (!mainVideo.duration) return;
      fill.style.width = (mainVideo.currentTime / mainVideo.duration * 100) + '%';
      timeEl.textContent = fmt(mainVideo.currentTime) + ' / ' + fmt(mainVideo.duration);
    });
    mainVideo.addEventListener('loadedmetadata', function () {
      timeEl.textContent = '0:00 / ' + fmt(mainVideo.duration);
    });
    track.addEventListener('click', function (e) {
      var r = track.getBoundingClientRect();
      mainVideo.currentTime = ((e.clientX - r.left) / r.width) * mainVideo.duration;
    });
  }

  /* ---------- 教程数据 ---------- */
  var LESSONS = {
    tire: {
      src: 'assets/video/tire-change.mp4',
      poster: 'assets/video/poster.jpg',
      meta: '换轮胎全流程 · 5 个步骤 · 28 秒',
      tools: ['剪式千斤顶', '断力杆', '掩车楔', '扭矩扳手'],
      chapters: [
        { t: 3, name: '先松螺母', time: '0:03' },
        { t: 8, name: '顶起车身', time: '0:08' },
        { t: 13, name: '拆下轮胎', time: '0:13' },
        { t: 17, name: '装回备胎', time: '0:17' },
        { t: 22, name: '对角拧紧', time: '0:22' }
      ]
    },
    wiper: {
      src: 'assets/video/wiper-change.mp4',
      poster: 'assets/video/wiper-poster.jpg',
      meta: '更换雨刮片 · 4 个步骤 · 21 秒',
      tools: ['新雨刮片', '毛巾', '玻璃水'],
      chapters: [
        { t: 3, name: '抬起雨刮臂', time: '0:03' },
        { t: 8, name: '拆下旧刮片', time: '0:08' },
        { t: 13, name: '装上新刮片', time: '0:13' },
        { t: 18, name: '放下试刮', time: '0:18' }
      ]
    }
  };

  var current = 'tire';
  var chapterList = $('#chapterList');
  var toolTags = $('#toolTags');
  var chaptersTitle = $('#chaptersTitle');
  var playerMeta = $('#playerMeta');

  function fmt(t) {
    t = Math.max(0, Math.floor(t || 0));
    return Math.floor(t / 60) + ':' + String(t % 60).padStart(2, '0');
  }

  function renderChapters(key) {
    var L = LESSONS[key];
    chapterList.innerHTML = '';
    L.chapters.forEach(function (c, i) {
      var li = document.createElement('li');
      li.dataset.t = c.t;
      if (i === 0) li.classList.add('is-active');
      li.innerHTML = '<span class="ch-no">' + String(i + 1).padStart(2, '0') + '</span>' +
        '<span class="ch-name">' + c.name + '</span>' +
        '<span class="ch-time">' + c.time + '</span>';
      li.addEventListener('click', function () {
        mainVideo.currentTime = c.t;
        mainVideo.play();
        Array.prototype.forEach.call(chapterList.children, function (n) {
          n.classList.remove('is-active');
        });
        li.classList.add('is-active');
      });
      chapterList.appendChild(li);
    });
    toolTags.innerHTML = L.tools.map(function (t) { return '<span>' + t + '</span>'; }).join('');
  }

  function loadLesson(key) {
    var L = LESSONS[key];
    current = key;
    mainVideo.pause();
    mainVideo.src = L.src;
    mainVideo.poster = L.poster;
    mainVideo.load();
    playerMeta.textContent = L.meta;
    fill.style.width = '0%';
    timeEl.textContent = '0:00 / 0:00';
    panel.classList.remove('is-playing');
    if (icon) {
      icon.firstElementChild.setAttribute('d', PLAY_ICON);
      icon.style.marginLeft = '3px';
    }
    renderChapters(key);
    Array.prototype.forEach.call(document.querySelectorAll('.lesson[data-lesson]'), function (el) {
      el.classList.toggle('is-now', el.dataset.lesson === key);
    });
    mainVideo.play().catch(function () {});
  }

  if (chapterList) {
    renderChapters('tire');
    mainVideo.addEventListener('click', function () {});
    Array.prototype.forEach.call(document.querySelectorAll('.lesson[data-lesson]'), function (el) {
      el.addEventListener('click', function () {
        if (el.dataset.lesson !== current) loadLesson(el.dataset.lesson);
        var r = panel.getBoundingClientRect();
        if (r.top < 0 || r.bottom > window.innerHeight) {
          panel.scrollIntoView({ behavior: 'smooth', block: 'center' });
        }
      });
    });
    mainVideo.addEventListener('timeupdate', function () {
      var items = chapterList.children;
      var cur = mainVideo.currentTime;
      var L = LESSONS[current];
      var idx = 0;
      for (var i = 0; i < L.chapters.length; i++) {
        if (cur >= L.chapters[i].t - 0.15) idx = i;
      }
      Array.prototype.forEach.call(items, function (li, i) {
        li.classList.toggle('is-active', i === idx);
      });
    });
  }

  /* ---------- 加入购物车 ---------- */
  var count = 2;
  var cartDot = $('.cart-dot');
  $$('[data-add]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      count += 1;
      if (cartDot) cartDot.textContent = count;
      btn.textContent = '已加入';
      btn.classList.add('is-done');
      toast('已加入购物车 · 共 ' + count + ' 件');
      setTimeout(function () {
        btn.textContent = '加入购物车';
        btn.classList.remove('is-done');
      }, 1800);
    });
  });

  /* ---------- 车型联动 ---------- */
  var MODELS = {
    '大众': ['朗逸', '速腾', '途观 L', '帕萨特'],
    '丰田': ['卡罗拉', '凯美瑞', 'RAV4 荣放', '汉兰达'],
    '本田': ['思域', '雅阁', 'CR-V', '飞度'],
    '比亚迪': ['秦 PLUS', '宋 PLUS', '汉', '海豹'],
    '特斯拉': ['Model 3', 'Model Y'],
    '宝马': ['3 系', '5 系', 'X3']
  };
  var YEARS = ['2026', '2025', '2024', '2023', '2022', '2021 及更早'];

  var fitBrand = $('#fitBrand');
  var fitModel = $('#fitModel');
  var fitYear = $('#fitYear');
  var fitForm = $('#fitForm');
  var fitResult = $('#fitResult');

  if (fitBrand) {
    fitBrand.addEventListener('change', function () {
      fitModel.innerHTML = '<option value="">选择车系</option>';
      (MODELS[fitBrand.value] || []).forEach(function (m) {
        var o = document.createElement('option');
        o.textContent = m;
        fitModel.appendChild(o);
      });
      if (!fitBrand.value) fitModel.innerHTML = '<option value="">选择车系</option>';
    });

    fitYear.innerHTML = '<option value="">选择年款</option>';
    YEARS.forEach(function (y) {
      var o = document.createElement('option');
      o.textContent = y;
      fitYear.appendChild(o);
    });

    fitForm.addEventListener('submit', function (e) {
      e.preventDefault();
      if (!fitBrand.value || !fitModel.value) {
        fitResult.innerHTML = '请先选择品牌与车系。';
        return;
      }
      var y = fitYear.value || '2024';
      fitResult.innerHTML = '<strong>' + fitBrand.value + ' ' + fitModel.value + '（' + y + '）</strong> 适配：205/55 R16 轮胎 · 前轮陶瓷刹车片 · 5W-30 机油。共 12 件配件。';
      toast('已为你筛选 12 件适配配件');
    });
  }

  /* ---------- 滚动淡入 ---------- */
  var revealTargets = $$('.section-head, .video-card, .chapters, .lesson, .product, .service-item, .fitment-inner, .player-panel');
  revealTargets.forEach(function (el) { el.classList.add('reveal'); });

  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) {
          en.target.classList.add('is-in');
          io.unobserve(en.target);
        }
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });
    revealTargets.forEach(function (el) { io.observe(el); });
  } else {
    revealTargets.forEach(function (el) { el.classList.add('is-in'); });
  }

})();
