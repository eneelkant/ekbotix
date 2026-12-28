(function () {
  const menuBtn = document.querySelector('.menu-toggle');
  const nav = document.querySelector('.nav-links');
  if (menuBtn && nav) {
    menuBtn.addEventListener('click', () => {
      const open = nav.classList.toggle('open');
      menuBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  }

  const year = document.getElementById('year');
  if (year) year.textContent = String(new Date().getFullYear());

  // Store filters
  const storeRoot = document.querySelector('[data-store]');
  if (storeRoot) {
    const cards = Array.from(storeRoot.querySelectorAll('[data-repo-card]'));
    const q = storeRoot.querySelector('#store-q');
    const cat = storeRoot.querySelector('#store-category');
    const lang = storeRoot.querySelector('#store-language');
    const sort = storeRoot.querySelector('#store-sort');
    const clear = storeRoot.querySelector('#store-clear');
    const count = storeRoot.querySelector('[data-store-count]');

    function apply() {
      const query = (q?.value || '').trim().toLowerCase();
      const category = cat?.value || '';
      const language = lang?.value || '';
      let visible = cards.slice();

      visible.forEach((card) => {
        const hay = (card.getAttribute('data-search') || '').toLowerCase();
        const c = card.getAttribute('data-category') || '';
        const l = card.getAttribute('data-language') || '';
        const okQ = !query || hay.includes(query);
        const okC = !category || c === category;
        const okL = !language || l === language;
        const show = okQ && okC && okL;
        card.hidden = !show;
      });

      visible = cards.filter((c) => !c.hidden);
      const mode = sort?.value || 'updated';
      visible.sort((a, b) => {
        if (mode === 'stars') {
          return Number(b.dataset.stars || 0) - Number(a.dataset.stars || 0);
        }
        return String(b.dataset.updated || '').localeCompare(String(a.dataset.updated || ''));
      });
      const parent = storeRoot.querySelector('[data-store-grid]');
      visible.forEach((el) => parent.appendChild(el));
      if (count) count.textContent = String(visible.length);
    }

    [q, cat, lang, sort].forEach((el) => el && el.addEventListener('input', apply));
    [q, cat, lang, sort].forEach((el) => el && el.addEventListener('change', apply));
    clear?.addEventListener('click', (e) => {
      e.preventDefault();
      if (q) q.value = '';
      if (cat) cat.value = '';
      if (lang) lang.value = '';
      if (sort) sort.value = 'updated';
      apply();
    });
    apply();
  }

  // Blog filters
  const blogRoot = document.querySelector('[data-blog]');
  if (blogRoot) {
    const cards = Array.from(blogRoot.querySelectorAll('[data-article-card]'));
    const q = blogRoot.querySelector('#blog-q');
    const cat = blogRoot.querySelector('#blog-category');
    function apply() {
      const query = (q?.value || '').trim().toLowerCase();
      const category = cat?.value || '';
      let n = 0;
      cards.forEach((card) => {
        const hay = (card.getAttribute('data-search') || '').toLowerCase();
        const c = card.getAttribute('data-category') || '';
        const show = (!query || hay.includes(query)) && (!category || c === category);
        card.hidden = !show;
        if (show) n += 1;
      });
      const count = blogRoot.querySelector('[data-blog-count]');
      if (count) count.textContent = String(n);
    }
    q?.addEventListener('input', apply);
    cat?.addEventListener('change', apply);
    apply();
  }
})();
