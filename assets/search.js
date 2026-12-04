// Minimal static search and TOC for the course site.
(function () {
  function textOf(node) {
    return (node.textContent || '').replace(/\s+/g, ' ').trim();
  }

  function buildToc() {
    const article = document.querySelector('article.markdown');
    if (!article) return;
    const headings = Array.from(article.querySelectorAll('h2, h3')).filter((h) => h.id);
    if (!headings.length) return;
    const nav = document.createElement('nav');
    nav.className = 'toc';
    nav.innerHTML = '<div class="toc-title">本节目录</div>';
    headings.forEach((h) => {
      const a = document.createElement('a');
      a.href = '#' + h.id;
      a.textContent = textOf(h);
      a.className = h.tagName === 'H3' ? 'toc-h3' : 'toc-h2';
      nav.appendChild(a);
    });
    article.insertBefore(nav, article.firstChild);
  }

  function initSearch() {
    const input = document.getElementById('course-search');
    const results = document.getElementById('search-results');
    if (!input || !results) return;
    const root = document.body.getAttribute('data-root') || '';
    let index = null;
    let loading = false;
    async function load() {
      if (index || loading) return;
      loading = true;
      try {
        const response = await fetch(root + 'search-index.json');
        index = await response.json();
      } catch (error) {
        results.textContent = '搜索索引加载失败';
      }
    }
    input.addEventListener('focus', load);
    input.addEventListener('input', () => {
      const q = input.value.trim().toLowerCase();
      results.innerHTML = '';
      if (!q) return;
      if (!index) {
        results.textContent = '加载中…';
        load().then(() => input.dispatchEvent(new Event('input')));
        return;
      }
      const hits = index
        .filter((item) => (item.title + ' ' + item.text + ' ' + item.headings.join(' ')).toLowerCase().includes(q))
        .slice(0, 8);
      if (!hits.length) {
        results.textContent = '没有匹配章节';
        return;
      }
      hits.forEach((item) => {
        const link = document.createElement('a');
        link.href = root + item.url;
        link.textContent = item.title;
        results.appendChild(link);
      });
    });
  }

  document.addEventListener('DOMContentLoaded', () => {
    buildToc();
    initSearch();
  });
})();
