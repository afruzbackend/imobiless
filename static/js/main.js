
// ===== Sticky offset: subnav header ostida qolmasligi uchun =====
(function () {
  const header = document.querySelector('.header');
  if (!header) return;
  const apply = () => {
    const h = Math.round(header.getBoundingClientRect().height);
    document.documentElement.style.setProperty('--stick-top', h + 'px');
  };
  apply();
  window.addEventListener('resize', apply);
  if (window.ResizeObserver) new ResizeObserver(apply).observe(header);
})();
// ===== Theme toggle =====
(function () {
  const KEY = 'im-theme';
  // Admin panel — data-force-light bo'lsa hech qanday tema o'zgarmasin
  const forceLight = document.documentElement.getAttribute('data-force-light') === 'true';
  if (forceLight) {
    document.documentElement.setAttribute('data-theme', 'light');
    window.toggleTheme = function(){}; // no-op
    return;
  }

  const saved = localStorage.getItem(KEY);
  if (saved) document.documentElement.setAttribute('data-theme', saved);

  // Dark rejimda quyosh (yoritishga o'tish), light rejimda oy — ikonka SVG sprite'dan
  const paintIcon = cur => {
    const id = cur === 'dark' ? '#i-sun' : '#i-moon';
    document.querySelectorAll('.theme-ic use').forEach(u => u.setAttribute('href', id));
  };

  window.toggleTheme = function () {
    const cur = document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', cur);
    localStorage.setItem(KEY, cur);
    paintIcon(cur);
  };
  document.addEventListener('DOMContentLoaded', function () {
    paintIcon(document.documentElement.getAttribute('data-theme') || 'light');
  });
})();

// ===== Smart search autocomplete =====
document.addEventListener('DOMContentLoaded', function () {
  const input = document.getElementById('searchInput');
  const box = document.getElementById('suggestBox');
  if (input && box) {
    let timer = null;
    const fmt = n => new Intl.NumberFormat('uz-UZ').format(n);
    // XSS himoyasi — HTML belgilarini escape qilish
    const esc = s => {
      const d = document.createElement('div');
      d.textContent = s;
      return d.innerHTML;
    };
    input.addEventListener('input', function () {
      const q = input.value.trim();
      clearTimeout(timer);
      if (q.length < 1) { box.classList.remove('open'); box.innerHTML = ''; return; }
      timer = setTimeout(() => {
        fetch(SUGGEST_URL + '?q=' + encodeURIComponent(q))
          .then(r => r.json())
          .then(data => {
            if (!data.results.length) { box.classList.remove('open'); return; }
            box.innerHTML = data.results.map(p => `
              <a href="${esc(p.url)}">
                ${p.image ? `<img src="${esc(p.image)}" alt="">` : '<img alt="">'}
                <span>
                  <span class="s-title">${esc(p.title)}</span><br>
                  <span class="s-cat">${esc(p.category)}</span>
                </span>
                <span class="s-price">${fmt(p.price)} so'm</span>
              </a>`).join('');
            box.classList.add('open');
          });
      }, 180);
    });
    document.addEventListener('click', e => {
      if (!input.contains(e.target) && !box.contains(e.target)) box.classList.remove('open');
    });
  }
});

// ===== Product gallery =====
function setMainImage(src, el) {
  const main = document.getElementById('mainImage');
  if (main) main.src = src;
  document.querySelectorAll('.gallery .thumbs img').forEach(i => i.classList.remove('active'));
  if (el) el.classList.add('active');
}

// ===== Lightbox =====
function openLightbox(src) {
  const lb = document.getElementById('lightbox');
  const img = document.getElementById('lightboxImg');
  if (lb && img) { img.src = src; lb.classList.add('open'); }
}
function closeLightbox() {
  const lb = document.getElementById('lightbox');
  if (lb) lb.classList.remove('open');
}

// ===== Scroll reveal (IntersectionObserver) =====
document.addEventListener('DOMContentLoaded', function () {
  const targets = document.querySelectorAll('.reveal, .section-head');
  if (!('IntersectionObserver' in window) || !targets.length) {
    targets.forEach(el => el.classList.add('in'));
    return;
  }
  const io = new IntersectionObserver((entries) => {
    entries.forEach(e => {
      if (e.isIntersecting) {
        e.target.classList.add('in');
        io.unobserve(e.target);
      }
    });
  }, { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });
  targets.forEach(el => io.observe(el));
});

// ===== Pointer glow tracking for tiles =====
document.addEventListener('mousemove', function (ev) {
  const el = ev.target.closest && ev.target.closest('.cat-tile, .feature-tile, .branch');
  if (!el) return;
  const r = el.getBoundingClientRect();
  el.style.setProperty('--mx', ((ev.clientX - r.left) / r.width * 100) + '%');
  el.style.setProperty('--my', ((ev.clientY - r.top) / r.height * 100) + '%');
});

// ===== Scroll progress bar =====
document.addEventListener('DOMContentLoaded', function () {
  const bar = document.createElement('div');
  bar.className = 'scroll-progress';
  document.body.appendChild(bar);
  const upd = () => {
    const h = document.documentElement;
    const pct = (h.scrollTop / (h.scrollHeight - h.clientHeight)) * 100 || 0;
    bar.style.width = pct + '%';
  };
  document.addEventListener('scroll', upd, { passive: true });
  upd();
});

// ===== Split-text word reveal (walks only text nodes, preserves inner tags) =====
document.addEventListener('DOMContentLoaded', function () {
  let idx = 0;
  const wrap = (node) => {
    if (node.nodeType === 3) {
      const frag = document.createDocumentFragment();
      const parts = node.textContent.split(/(\s+)/);
      parts.forEach(p => {
        if (!p) return;
        if (/^\s+$/.test(p)) {
          frag.appendChild(document.createTextNode(p));
        } else {
          const s = document.createElement('span');
          s.className = 'split-word';
          s.textContent = p;
          s.style.animationDelay = (0.06 * (idx++) + 0.1) + 's';
          frag.appendChild(s);
        }
      });
      node.parentNode.replaceChild(frag, node);
    } else if (node.nodeType === 1 && !node.classList.contains('split-word')) {
      // Don't split inline gradient spans — wrap them as one animated unit
      if (node.classList.contains('g')) {
        const s = document.createElement('span');
        s.className = 'split-word';
        s.style.animationDelay = (0.06 * (idx++) + 0.1) + 's';
        node.parentNode.insertBefore(s, node);
        s.appendChild(node);
      } else {
        [...node.childNodes].forEach(wrap);
      }
    }
  };
  document.querySelectorAll('.split-text').forEach(el => {
    idx = 0;
    [...el.childNodes].forEach(wrap);
  });
});

// ===== Magnetic buttons =====
document.addEventListener('DOMContentLoaded', function () {
  document.querySelectorAll('.btn-magnetic').forEach(btn => {
    btn.addEventListener('mousemove', e => {
      const r = btn.getBoundingClientRect();
      const mx = e.clientX - r.left - r.width / 2;
      const my = e.clientY - r.top - r.height / 2;
      btn.style.setProperty('--mx', mx + 'px');
      btn.style.setProperty('--my', my + 'px');
    });
    btn.addEventListener('mouseleave', () => {
      btn.style.setProperty('--mx', '0px');
      btn.style.setProperty('--my', '0px');
    });
  });
});

// ===== Count-up numbers =====
document.addEventListener('DOMContentLoaded', function () {
  const nums = document.querySelectorAll('.count-up');
  if (!nums.length || !('IntersectionObserver' in window)) return;
  const fmt = n => new Intl.NumberFormat('uz-UZ').format(Math.round(n));
  const io = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (!entry.isIntersecting) return;
      const el = entry.target;
      const target = parseFloat(el.dataset.count || '0');
      const suffix = el.dataset.suffix || '';
      const dur = 1600; const start = performance.now();
      const step = (t) => {
        const p = Math.min(1, (t - start) / dur);
        const eased = 1 - Math.pow(1 - p, 3);
        el.textContent = fmt(target * eased) + suffix;
        if (p < 1) requestAnimationFrame(step);
      };
      requestAnimationFrame(step);
      io.unobserve(el);
    });
  }, { threshold: 0.4 });
  nums.forEach(n => io.observe(n));
});

// ===== Sticky scrollytelling =====
document.addEventListener('DOMContentLoaded', function () {
  const story = document.querySelector('.sticky-story');
  if (!story) return;
  const stage = story.querySelector('.stage');
  const layers = story.querySelectorAll('.visual .layer');
  const dots = story.querySelectorAll('.steps b');
  const texts = story.querySelectorAll('.stage-text .step-text');
  const total = story.offsetHeight - window.innerHeight;
  const upd = () => {
    const r = story.getBoundingClientRect();
    const p = Math.min(1, Math.max(0, -r.top / total));
    const step = p < .33 ? 0 : p < .66 ? 1 : 2;
    layers.forEach((l, i) => l.classList.toggle('active', i === step));
    dots.forEach((d, i) => d.classList.toggle('on', i === step));
    texts.forEach((t, i) => t.classList.toggle('active', i === step));
    stage.dataset.step = String(step + 1);
  };
  document.addEventListener('scroll', upd, { passive: true });
  upd();
});

// ===== 3D card tilt =====
document.addEventListener('DOMContentLoaded', function () {
  if (matchMedia('(pointer:coarse)').matches) return;
  document.querySelectorAll('.card, .feature-tile').forEach(card => {
    card.addEventListener('mousemove', e => {
      const r = card.getBoundingClientRect();
      const mx = (e.clientX - r.left) / r.width - 0.5;
      const my = (e.clientY - r.top) / r.height - 0.5;
      card.classList.add('tilting');
      card.style.setProperty('--ry', (mx * 8).toFixed(2) + 'deg');
      card.style.setProperty('--rx', (-my * 8).toFixed(2) + 'deg');
    });
    card.addEventListener('mouseleave', () => {
      card.classList.remove('tilting');
      card.style.setProperty('--ry', '0deg');
      card.style.setProperty('--rx', '0deg');
    });
  });
});

// ===== Confetti burst on CTA click =====
window.confettiBurst = function(x, y) {
  const canvas = document.createElement('canvas');
  canvas.style.cssText = 'position:fixed;inset:0;pointer-events:none;z-index:9999';
  canvas.width = window.innerWidth; canvas.height = window.innerHeight;
  document.body.appendChild(canvas);
  const ctx = canvas.getContext('2d');
  const colors = ['#f5c518', '#e30613', '#ffffff', '#ff8000'];
  const parts = Array.from({ length: 90 }, () => ({
    x, y,
    vx: (Math.random() - .5) * 12,
    vy: (Math.random() - 1) * 10 - 4,
    g: 0.35 + Math.random() * .2,
    r: 4 + Math.random() * 4,
    c: colors[Math.floor(Math.random() * colors.length)],
    rot: Math.random() * Math.PI, vr: (Math.random() - .5) * .4,
    life: 60 + Math.random() * 40,
  }));
  const tick = () => {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    let alive = 0;
    parts.forEach(p => {
      if (p.life <= 0) return;
      alive++; p.life--;
      p.vy += p.g; p.x += p.vx; p.y += p.vy; p.rot += p.vr;
      ctx.save(); ctx.translate(p.x, p.y); ctx.rotate(p.rot);
      ctx.fillStyle = p.c; ctx.fillRect(-p.r/2, -p.r/2, p.r, p.r * 1.6);
      ctx.restore();
    });
    if (alive > 0) requestAnimationFrame(tick);
    else canvas.remove();
  };
  tick();
};
document.addEventListener('click', function(e){
  const cta = e.target.closest && e.target.closest('.hero .btn-primary, .callout .btn-primary');
  if (!cta) return;
  window.confettiBurst(e.clientX, e.clientY);
});

// ===== Nasiya kalkulyatori (muddat bo'yicha foiz) =====
document.addEventListener('DOMContentLoaded', function () {
  const calc = document.querySelector('.calc');
  if (!calc) return;
  const priceEl  = calc.querySelector('#calc-price');
  // .calc klassi bosh sahifadagi "xizmatlar" blokida ham ishlatiladi — u yerda kalkulyator yo'q
  if (!priceEl) return;
  const priceOut = calc.querySelector('#calc-price-out');
  const termPills = calc.querySelectorAll('.term-pills button');
  const monthly  = calc.querySelector('#calc-monthly');
  const totalOut = calc.querySelector('#calc-total');
  const overOut  = calc.querySelector('#calc-over');
  const rateOut  = calc.querySelector('#calc-rate');
  const fmt = n => new Intl.NumberFormat('uz-UZ').format(Math.round(n));

  // Muddat → komissiya foizi
  const RATES = { 3: 5, 6: 10, 12: 20, 18: 25, 24: 30 };
  let term = 12;

  const render = () => {
    const price = +priceEl.value;
    const ratePct = RATES[term] || 20;
    const rate = ratePct / 100;
    const total = price * (1 + rate);
    const mo = total / term;
    const over = total - price;
    const pct = ((price - +priceEl.min) / (+priceEl.max - +priceEl.min)) * 100;
    priceEl.style.setProperty('--pct', pct + '%');
    priceOut.textContent = fmt(price) + " so'm";
    monthly.textContent = fmt(mo);
    totalOut.textContent = fmt(total) + " so'm";
    overOut.textContent  = "+" + fmt(over) + " so'm (" + ratePct + "%)";
    if (rateOut) rateOut.textContent = ratePct + "%";
    monthly.classList.remove('bump'); void monthly.offsetWidth; monthly.classList.add('bump');
  };
  priceEl.addEventListener('input', render);
  termPills.forEach(b => b.addEventListener('click', () => {
    termPills.forEach(x => x.classList.remove('on'));
    b.classList.add('on');
    term = +b.dataset.term;
    render();
  }));
  render();
});

// ===== Toast notifications =====
window.toast = function(msg, type = 'success', ms = 2600) {
  const stack = document.getElementById('toast-stack');
  if (!stack) return;
  const el = document.createElement('div');
  el.className = 'toast ' + type;
  const icon = type === 'error' ? '⚠' : type === 'info' ? 'ℹ' : '✓';
  el.innerHTML = `<span class="icon">${icon}</span> ${msg}`;
  stack.appendChild(el);
  setTimeout(() => { el.classList.add('out'); setTimeout(() => el.remove(), 350); }, ms);
};

// ===== Wishlist heart (AJAX) =====
document.addEventListener('submit', function (e) {
  const form = e.target.closest('.js-wishlist');
  if (!form) return;
  e.preventDefault();
  const btn = form.querySelector('.heart-btn');
  const fd = new FormData(form);
  fetch(form.action, {
    method: 'POST', body: fd, credentials: 'same-origin',
    headers: { 'X-Requested-With': 'XMLHttpRequest' },
  }).then(r => r.json()).then(data => {
    if (data.state === 'added') {
      btn.classList.add('on', 'pop');
      window.toast('Sevimlilarga qo\'shildi ♥', 'success');
    } else {
      btn.classList.remove('on'); btn.classList.add('pop');
      window.toast('Sevimlilardan olindi');
    }
    // Update badge count
    document.querySelectorAll('.icon-btn[href*="wishlist"] .cart-badge').forEach(b => {
      if (data.count > 0) b.textContent = data.count; else b.remove();
    });
    setTimeout(() => btn.classList.remove('pop'), 500);
  }).catch(() => window.toast('Xatolik yuz berdi', 'error'));
});

// ===== Coupon apply (AJAX) =====
document.addEventListener('submit', function (e) {
  const form = e.target.closest('.js-coupon');
  if (!form) return;
  e.preventDefault();
  const fd = new FormData(form);
  fetch(form.action, {
    method: 'POST', body: fd, credentials: 'same-origin',
    headers: { 'X-Requested-With': 'XMLHttpRequest' },
  }).then(r => r.json()).then(data => {
    if (data.ok) {
      window.toast(`Kupon qo'llandi: -${data.percent}%`, 'success');
      setTimeout(() => location.reload(), 700);
    } else {
      window.toast(data.error || 'Kupon topilmadi', 'error');
    }
  });
});

// ===== 3D iframe loading indicator (Sketchfab yuklanish paytida) =====
function initPd3dLoaders() {
  const MIN_SHOW_MS = 5000;   // Kamida shu vaqt ko'rsatiladi
  const MAX_WAIT_MS = 15000;  // Fallback

  document.querySelectorAll('.pd3d-wrap').forEach(wrap => {
    const iframe = wrap.querySelector('iframe');
    if (!iframe) return;
    let loader = wrap.querySelector('.brand-loader');
    if (!loader) {
      loader = document.createElement('div');
      loader.className = 'brand-loader';
      loader.innerHTML = `
        <div class="brand-loader-inner">
          <div class="brand-loader-logo"><img src="/static/img/logo.svg" alt=""></div>
          <div class="brand-loader-bar"><span></span></div>
          <div class="brand-loader-txt">3D model yuklanmoqda</div>
          <div class="brand-loader-sub">Biroz kuting :)</div>
        </div>`;
      wrap.insertBefore(loader, iframe);
    }
    const startedAt = performance.now();
    let hidden = false;
    const hide = () => {
      if (hidden) return; hidden = true;
      const elapsed = performance.now() - startedAt;
      const wait = Math.max(0, MIN_SHOW_MS - elapsed);
      setTimeout(() => loader.classList.add('gone'), wait);
    };
    iframe.addEventListener('load', hide, { once: true });
    setTimeout(hide, MAX_WAIT_MS);
  });
}
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', initPd3dLoaders);
} else {
  initPd3dLoaders();
}

// ===== Toast notifications (Apple-style) =====
(function(){
  const host = document.createElement('div');
  host.className = 'toast-host';
  document.addEventListener('DOMContentLoaded', () => document.body.appendChild(host));
  const iconOf = t => ({ok:'✓', err:'⚠', warn:'!', info:'ⓘ'})[t] || '';
  window.toast = function(text, type='info', ms=2600){
    const el = document.createElement('div');
    el.className = 'toast ' + type;
    el.innerHTML = `<span class="ico">${iconOf(type)}</span><span>${text}</span>`;
    (document.body.contains(host) ? host : document.body).appendChild(el);
    setTimeout(()=>{ el.classList.add('hide'); setTimeout(()=>el.remove(), 400); }, ms);
  };
})();

// ===== Wishlist heart + Compare buttons (AJAX) =====
function _csrf(){ return document.cookie.match(/csrftoken=([^;]+)/)?.[1] || ''; }
document.addEventListener('click', function(e){
  // Wishlist toggle
  const wish = e.target.closest && e.target.closest('.wish-btn[data-toggle]');
  if (wish) {
    e.preventDefault();
    fetch(wish.dataset.toggle, {
      method:'POST',
      headers:{'X-Requested-With':'XMLHttpRequest','X-CSRFToken':_csrf()},
      credentials:'same-origin',
      redirect:'manual',
    }).then(r => {
      // Django @login_required → 302 redirect (opaqueredirect for manual mode)
      if (r.type === 'opaqueredirect' || r.status === 0 || r.status === 401 || r.status === 403) {
        window.toast && window.toast('Sevimliga qo\'shish uchun kirishingiz kerak', 'warn');
        setTimeout(()=>{ location.href = '/hisob/login/?next='+location.pathname; }, 1100);
        return null;
      }
      const ct = r.headers.get('content-type') || '';
      if (!ct.includes('application/json')) {
        window.toast && window.toast('Kirishingiz kerak', 'warn');
        setTimeout(()=>{ location.href = '/hisob/login/?next='+location.pathname; }, 1100);
        return null;
      }
      return r.json();
    }).then(d => {
      if (!d) return;
      wish.classList.toggle('on', d.state === 'added');
      window.toast && window.toast(d.state === 'added' ? '❤ Sevimliga qo\'shildi' : 'Sevimlilardan olindi', 'ok');
    }).catch(err => {
      console.error(err);
      window.toast && window.toast('Xatolik yuz berdi', 'err');
    });
    return;
  }
  // Compare toggle
  const cmp = e.target.closest && e.target.closest('.cmp-btn[data-add]');
  if (cmp) {
    e.preventDefault();
    fetch(cmp.dataset.add, {
      method:'GET', headers:{'X-Requested-With':'XMLHttpRequest'}, credentials:'same-origin',
    }).then(r => r.json()).then(d => {
      if (d.ok === false) {
        window.toast && window.toast('⚠ ' + (d.error || 'Xatolik'), 'warn', 3600);
        return;
      }
      cmp.classList.add('on');
      window.toast && window.toast('⚖ Solishtirishga qo\'shildi (' + d.count + '/3)', 'ok');
    }).catch(()=>window.toast && window.toast('Xatolik', 'err'));
  }
});

// ===== Coupon apply (AJAX on cart) =====
document.addEventListener('submit', function(e){
  const form = e.target.closest && e.target.closest('form.coupon-form');
  if (!form) return;
  e.preventDefault();
  const fd = new FormData(form);
  fd.set('csrfmiddlewaretoken', _csrf());
  fetch(form.action, {
    method:'POST', body: fd,
    headers:{'X-Requested-With':'XMLHttpRequest'}, credentials:'same-origin',
  }).then(r=>r.json()).then(d=>{
    if (d.ok) {
      window.toast && window.toast(`✓ Kupon: -${d.percent}%`, 'ok');
      setTimeout(()=>location.reload(), 700);
    } else {
      window.toast && window.toast(d.error || 'Kupon topilmadi', 'err');
    }
  }).catch(()=>window.toast && window.toast('Xatolik', 'err'));
});

// ===== Qty controls (cart) =====
function changeQty(btn, delta) {
  const input = btn.parentElement.querySelector('input');
  let v = parseInt(input.value || '1') + delta;
  if (v < 1) v = 1;
  input.value = v;
  const form = btn.closest('form');
  if (form) form.submit();
}
