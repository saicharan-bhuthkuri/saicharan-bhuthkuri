(function () {
  function esc(s) {
    return String(s ?? '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function showToast(msg) {
    const el = document.getElementById('toast');
    if (!el) return;
    el.textContent = msg;
    el.classList.add('show');
    clearTimeout(showToast._t);
    showToast._t = setTimeout(() => el.classList.remove('show'), 2200);
  }

  // Theme toggle (persisted)
  const themeBtn = document.getElementById('theme-toggle');
  if (themeBtn) {
    themeBtn.addEventListener('click', () => {
      const next = document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
      document.documentElement.setAttribute('data-theme', next);
      try { localStorage.setItem('sv-theme', next); } catch (e) {}
    });
  }

  // Mobile nav drawer
  const menuBtn = document.getElementById('menu-toggle');
  const mobileNav = document.getElementById('mobile-nav');
  if (menuBtn && mobileNav) {
    const closeNav = () => {
      menuBtn.setAttribute('aria-expanded', 'false');
      mobileNav.classList.remove('open');
      mobileNav.setAttribute('aria-hidden', 'true');
    };
    menuBtn.addEventListener('click', () => {
      const open = menuBtn.getAttribute('aria-expanded') !== 'true';
      menuBtn.setAttribute('aria-expanded', String(open));
      mobileNav.classList.toggle('open', open);
      mobileNav.setAttribute('aria-hidden', String(!open));
    });
    mobileNav.querySelectorAll('a').forEach((a) => a.addEventListener('click', closeNav));
  }

  // Animated Accordions — zero ▸ markers!
  function setAccordion(acc, open) {
    const btn = acc.querySelector('.accordion-trigger');
    const panel = acc.querySelector('.accordion-panel');
    if (!btn || !panel) return;
    btn.setAttribute('aria-expanded', String(open));
    panel.classList.toggle('open', open);
  }

  document.querySelectorAll('.accordion').forEach((acc) => {
    const btn = acc.querySelector('.accordion-trigger');
    if (!btn) return;
    btn.addEventListener('click', () => {
      setAccordion(acc, btn.getAttribute('aria-expanded') !== 'true');
    });
  });

  // Copy email button
  const emailBtn = document.getElementById('copy-email');
  if (emailBtn) {
    emailBtn.addEventListener('click', async () => {
      const email = emailBtn.getAttribute('data-email') || 'saivortex.dev@gmail.com';
      try {
        await navigator.clipboard.writeText(email);
        showToast('Copied ' + email);
      } catch (e) {
        window.location.href = 'mailto:' + email;
      }
    });
  }

  const ICONS = {
    folder: '<path d="M4 20h16a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.93a2 2 0 0 1-1.66-.9l-.82-1.2A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13c0 1.1.9 2 2 2Z"/>',
    git: '<circle cx="18" cy="18" r="3"/><circle cx="6" cy="6" r="3"/><path d="M6 21V9a9 9 0 0 0 9 9"/>',
    globe: '<circle cx="12" cy="12" r="10"/><path d="M2 12h20"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>',
    lock: '<rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>',
    activity: '<path d="M22 12h-4l-3 9L9 3l-3 9H2"/>',
    star: '<path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/>',
  };

  function iconBox(icon, cls) {
    return `<div class="icon-box ${cls}"><svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${ICONS[icon]}</svg></div>`;
  }

  function renderProfile(data) {
    if (!data) return;
    const s = data.stats || {};
    const fmt = (n) => Number(n || 0).toLocaleString();

    document.getElementById('m-repos').innerHTML = `${s.totalRepos} <small>(${s.publicRepos} pub • ${s.privateRepos} priv)</small>`;
    document.getElementById('m-contribs').textContent = fmt(s.contributions);
    document.getElementById('m-langs').textContent = String(s.languagesCount || 0);
    document.getElementById('m-streak').textContent = `${s.streakWeeks}/13 wks`;
    document.getElementById('soc-linkedin-txt').textContent = `LinkedIn • ${data.linkedinFollowers || '4500+'}`;
    document.getElementById('hero-meta').innerHTML = `<span class="meta-dot"></span>${esc(data.location)} • ${esc(data.education)} • ${esc(data.linkedinFollowers)} LinkedIn • ${esc(data.githubFollowers)} GitHub`;
    document.getElementById('pub-count-badge').textContent = `${s.publicRepos} REPOS`;
    document.getElementById('priv-count-badge').textContent = `${s.privateRepos} REPOS`;
    document.getElementById('stack-sub').textContent = `${s.languagesCount} languages across ${s.totalRepos} repositories`;
    document.getElementById('pet-badge').textContent = `STREAK ${s.streakWeeks}/13 WEEKS`;
    document.getElementById('pet-contribs').textContent = fmt(s.contributions);
    document.getElementById('pet-stage').textContent = `contributions this year • ${s.stage || 'active'}`;
    document.getElementById('pet-meta').textContent = `${s.activeWeeks}/${s.totalWeeks} active weeks • ${s.languagesCount} languages used`;
    document.getElementById('pet-streak-lbl').textContent = `STREAK ${s.streakWeeks}/13 WEEKS`;
    document.getElementById('footer-synced').textContent = `Auto-synced via GitHub Actions • ${data.syncedAt}`;

    // Featured Public
    const pubGrid = document.getElementById('featured-public');
    pubGrid.innerHTML = (data.featuredPublic || []).map((r) => `
      <a class="proj-card glass" href="${esc(r.url)}" target="_blank" rel="noopener noreferrer">
        <div class="proj-top">
          <span class="proj-badge">PUBLIC</span>
          <span class="proj-stars">★ ${r.stars} &nbsp;↗</span>
        </div>
        <div class="proj-name">${esc(r.name)}</div>
        <div class="proj-foot">
          <span class="lang-tag"><span class="lang-dot" style="background:${esc(r.color)}"></span>${esc(r.language)}</span>
          <span class="proj-date">${esc(r.updated)}</span>
        </div>
      </a>`).join('');

    // Featured Private
    const privGrid = document.getElementById('featured-private');
    privGrid.innerHTML = (data.featuredPrivate || []).map((r) => `
      <div class="proj-card glass is-private">
        <div class="proj-top">
          <span class="proj-badge priv"><svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4"><rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg> PRIVATE</span>
          <span class="proj-stars">★ ${r.stars}</span>
        </div>
        <div class="proj-name">${esc(r.name)}</div>
        <div class="proj-foot">
          <span class="lang-tag"><span class="lang-dot" style="background:${esc(r.color)}"></span>${esc(r.language)}</span>
          <span class="proj-date">${esc(r.updated)}</span>
        </div>
      </div>`).join('');

    // Public table with search & language filter
    const langSel = document.getElementById('pub-lang-filter');
    const pubLangs = [...new Set((data.publicRepos || []).map((r) => r.language))].sort();
    langSel.innerHTML = '<option value="">All languages</option>' + pubLangs.map((l) => `<option value="${esc(l)}">${esc(l)}</option>`).join('');

    const searchInput = document.getElementById('pub-search');
    const pubBody = document.getElementById('pub-table-body');
    const drawPub = () => {
      const q = (searchInput.value || '').trim().toLowerCase();
      const lang = langSel.value;
      const list = (data.publicRepos || []).filter((r) => (!q || r.name.toLowerCase().includes(q)) && (!lang || r.language === lang));
      pubBody.innerHTML = list.length
        ? list.map((r) => `
          <a class="repo-row" href="${esc(r.url)}" target="_blank" rel="noopener noreferrer">
            <span class="repo-name">${esc(r.name)}</span>
            <span class="repo-lang-cell"><span class="lang-pill"><span class="lang-dot" style="background:${esc(r.color)}"></span>${esc(r.language)}</span></span>
            <span class="repo-stars">★ ${r.stars}</span>
            <span class="repo-date">${esc(r.updated)}</span>
          </a>`).join('')
        : '<div class="empty-msg">No repositories match that filter.</div>';
    };
    searchInput.addEventListener('input', drawPub);
    langSel.addEventListener('change', drawPub);
    drawPub();

    // Private table
    document.getElementById('priv-table-body').innerHTML = (data.privateRepos || []).map((r) => `
      <div class="repo-row">
        <span class="repo-name">🔒 ${esc(r.name)}</span>
        <span class="repo-lang-cell"><span class="lang-pill"><span class="lang-dot" style="background:${esc(r.color)}"></span>${esc(r.language)}</span></span>
        <span class="repo-stars">★ ${r.stars}</span>
        <span class="repo-date">${esc(r.updated)}</span>
      </div>`).join('');

    // Stats bar
    const fifth = s.totalStars > 0
      ? [String(s.totalStars), 'Total Stars', 'star', 'c-purple-box']
      : [`${s.activeWeeks}/${s.totalWeeks}`, 'Active Weeks', 'activity', 'c-green-box'];
    const barItems = [
      [String(s.totalRepos), 'Total Repos', 'folder', 'c-teal-box'],
      [fmt(s.contributions), 'Contributions', 'git', 'c-purple-box'],
      [String(s.publicRepos), 'Public Repos', 'globe', 'c-blue-box'],
      [String(s.privateRepos), 'Private Repos', 'lock', 'c-pink-box'],
      fifth,
    ];
    document.getElementById('stats-bar').innerHTML = barItems.map(([val, lbl, ic, cls]) => `
      <div class="stat-item">${iconBox(ic, cls)}<div><strong>${esc(val)}</strong><span>${esc(lbl)}</span></div></div>`).join('');

    // Tech stack bar, legend & interactive chips
    const top = data.topLanguages || [];
    const restPct = Math.max(0, 100 - top.reduce((a, b) => a + (b.pct || 0), 0));
    document.getElementById('lang-bar').innerHTML = top.map((l) => `<span style="width:${Math.max(2, l.pct)}%;background:${esc(l.color)}" title="${esc(l.name)} ${l.pct}%"></span>`).join('')
      + (restPct > 0 ? `<span style="width:${restPct}%;background:var(--dim)" title="Other ${restPct}%"></span>` : '');
    document.getElementById('lang-legend').innerHTML = top.map((l) => `<div class="legend-item"><span class="lang-dot" style="background:${esc(l.color)}"></span><span>${esc(l.name)} <small>${l.pct}%</small></span></div>`).join('');
    document.getElementById('lang-chips').innerHTML = (data.languages || []).map((l) => `<button class="lang-chip" type="button" data-lang="${esc(l.name)}"><span class="lang-dot" style="background:${esc(l.color)}"></span><span>${esc(l.name)}</span><small>${l.repos}</small></button>`).join('');

    document.querySelectorAll('.lang-chip').forEach((chip) => {
      chip.addEventListener('click', () => {
        const chosen = chip.getAttribute('data-lang');
        if (pubLangs.includes(chosen)) {
          langSel.value = chosen;
          drawPub();
          const accPub = document.getElementById('acc-public');
          setAccordion(accPub, true);
          accPub.scrollIntoView({ behavior: 'smooth', block: 'start' });
        } else {
          showToast(chosen + ' appears in private or secondary files');
        }
      });
    });

    // Pet pills & streak blocks
    document.getElementById('pet-pills').innerHTML = top.slice(0, 6).map((l) => `<span class="pet-pill" style="border-color:${esc(l.color)}88"><span class="lang-dot" style="background:${esc(l.color)}"></span>${esc(l.name)}</span>`).join('');
    document.getElementById('streak-blocks').innerHTML = Array.from({ length: 13 }, (_, i) => {
      const cls = i < s.streakWeeks ? (i < 7 ? 'on-teal' : 'on-purple') : '';
      return `<span class="${cls}"></span>`;
    }).join('');
  }

  // Load live JSON over HTTP (GitHub Pages), fallback cleanly to docs/data.js offline
  if (location.protocol === 'http:' || location.protocol === 'https:') {
    fetch('./data.json', { cache: 'no-store' })
      .then((r) => (r.ok ? r.json() : Promise.reject()))
      .then(renderProfile)
      .catch(() => renderProfile(window.__PROFILE_DATA__));
  } else {
    renderProfile(window.__PROFILE_DATA__);
  }
})();
