/* Kakshya shared helpers. No analytics, no cookies, no network calls. */
(function(){
  'use strict';
  const K = window.K = {};
  K.$ = id => document.getElementById(id);
  K.clamp = (x,a,b) => x<a?a:x>b?b:x;
  K.lerp = (a,b,k) => a+(b-a)*k;
  K.fmt0 = new Intl.NumberFormat('en-IN',{maximumFractionDigits:0});
  K.fmt1 = new Intl.NumberFormat('en-IN',{maximumFractionDigits:1,minimumFractionDigits:1});
  K.fmt2 = new Intl.NumberFormat('en-IN',{maximumFractionDigits:2,minimumFractionDigits:2});
  K.G0 = 9.80665;             // standard gravity, m/s^2
  K.MU = 3.986004418e14;      // Earth's GM, m^3/s^2
  K.RE = 6371e3;              // mean Earth radius, m
  K.reducedMotion = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);

  /* Size a canvas to its CSS box at device pixel ratio; returns {ctx,w,h}. */
  K.fitCanvas = function(cv){
    const dpr = Math.min(2, window.devicePixelRatio||1);
    const w = cv.clientWidth, h = cv.clientHeight;
    if (cv.width !== Math.round(w*dpr) || cv.height !== Math.round(h*dpr)){ cv.width = Math.round(w*dpr); cv.height = Math.round(h*dpr); }
    const ctx = cv.getContext('2d'); ctx.setTransform(dpr,0,0,dpr,0,0);
    return {ctx, w, h};
  };

  /* Wire a range input to an <output> with a formatter; returns a getter. */
  K.slider = function(id, fmt, onInput){
    const el = K.$(id), out = document.querySelector('output[for="'+id+'"]');
    const upd = () => { if (out) out.textContent = fmt(+el.value); if (onInput) onInput(+el.value); };
    el.addEventListener('input', upd); upd();
    return () => +el.value;
  };

  /* Self-tests: pages register checks with K.test(name, fn). They only run when the
     page is opened with ?selftest=1 (tools/check.py does this headlessly). A test
     passes unless it throws; K.assert throws with a message. */
  const tests = [];
  K.test = (name, fn) => tests.push([name, fn]);
  K.assert = (cond, msg) => { if (!cond) throw new Error(msg || 'assertion failed'); };

  /* Pages call K.ready() after their own setup; the headless check looks for it. */
  K.ready = async function(){
    document.documentElement.setAttribute('data-ready','1');
    const e = document.documentElement.getAttribute('data-errors');
    console.info('kakshya:ready ' + (e ? 'errors=' + e : 'clean'));
    if (!/[?&]selftest=1/.test(location.search)) return;
    // layout check, valid at any window size: nothing may stick out past the viewport
    tests.unshift(['no horizontal overflow at ' + innerWidth + 'px', () => {
      const W = document.documentElement.clientWidth, wide = [...document.querySelectorAll('body *')]
        .filter(e => { const r = e.getBoundingClientRect(); return r.width && r.right > W + 1 && !e.closest('.table-scroll,.formula'); })
        .slice(0, 5).map(e => e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + (e.className && typeof e.className === 'string' ? '.' + e.className.split(' ')[0] : '') + '@' + Math.round(e.getBoundingClientRect().right));
      K.assert(!wide.length && document.documentElement.scrollWidth <= W + 1, 'viewport ' + W + ', page ' + document.documentElement.scrollWidth + ': ' + wide.join(', '));
    }]);
    for (const [name, fn] of tests){
      try { await fn(); console.info('kakshya:test ok ' + name); }
      catch (err){ console.info('kakshya:test FAIL ' + name + ': ' + (err && err.message || err)); }
    }
    console.info('kakshya:tests done ' + tests.length);
  };
})();
