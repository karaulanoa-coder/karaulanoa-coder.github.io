/* Согласие на аналитику и Яндекс Метрика. Счётчик загружается только после «Хорошо». */
(function () {
  var ID = 116582788, KEY = 'ow-analytics', en = document.documentElement.lang === 'en';
  function get() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function set(v) { try { v ? localStorage.setItem(KEY, v) : localStorage.removeItem(KEY); } catch (e) {} }
  function start() {
    if (window.ym) return;
    window.ym = function () { (window.ym.a = window.ym.a || []).push(arguments); };
    window.ym.l = 1 * new Date();
    var s = document.createElement('script');
    s.async = true; s.src = 'https://mc.yandex.ru/metrika/tag.js';
    document.head.appendChild(s);
    window.ym(ID, 'init', { clickmap: false, webvisor: false, trackLinks: true, accurateTrackBounce: true });
  }
  function ask() {
    if (document.getElementById('ow-consent')) return;
    var b = document.createElement('div');
    b.id = 'ow-consent'; b.setAttribute('role', 'region'); b.setAttribute('aria-label', en ? 'Analytics' : 'Аналитика');
    b.style.cssText = 'position:fixed;left:16px;right:16px;bottom:16px;z-index:60;max-width:560px;margin:0 auto;padding:16px 18px;border-radius:16px;background:#131b2c;border:1px solid #2a3650;color:#cbd5e1;font:14px/1.5 Inter,sans-serif;box-shadow:0 12px 40px rgba(0,0,0,.5);display:flex;flex-wrap:wrap;gap:12px;align-items:center';
    var btn = 'min-height:44px;padding:0 18px;border-radius:10px;font:600 14px Inter,sans-serif;cursor:pointer;border:1px solid #475569;background:#090d16;color:#f8fafc';
    b.innerHTML = '<div style="flex:1 1 260px">' + (en
      ? 'I would like to count visits with Yandex Metrica, which uses cookies. <a href="/politika/" style="color:#22d3ee;text-decoration:underline">Details</a> (in Russian)'
      : 'Хочу считать посещения через Яндекс Метрику, она использует cookie. <a href="/politika/" style="color:#22d3ee;text-decoration:underline">Подробнее</a>') +
      '</div><button type="button" data-v="no" style="' + btn + '">' + (en ? 'No thanks' : 'Не нужно') + '</button><button type="button" data-v="yes" style="' + btn + '">' + (en ? 'Fine' : 'Хорошо') + '</button>';
    b.addEventListener('click', function (e) {
      var v = e.target.getAttribute('data-v'); if (!v) return;
      set(v); b.remove(); if (v === 'yes') start();
    });
    document.body.appendChild(b);
  }
  var v = get();
  if (v === 'yes') start(); else if (v !== 'no') ask();
  document.addEventListener('click', function (e) {
    if (e.target.closest && e.target.closest('[data-cookie-reset]')) {
      var on = !!window.ym; set(null); if (on) location.reload(); else ask();
    }
  });
})();
