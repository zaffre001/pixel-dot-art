// shared by docs/index.html (ko) and docs/en/index.html (en)
(() => {
  const ko = document.documentElement.lang === 'ko';
  const T = ko ? { copy: '복사', done: '복사됨', fail: '실패' } : { copy: 'Copy', done: 'Copied', fail: 'Failed' };
  const grid = document.getElementById('grid-toggle');
  if (grid) grid.addEventListener('change', e => document.body.classList.toggle('show-grid', e.target.checked));
  const tabs = [...document.querySelectorAll('[role=tab]')];
  tabs.forEach(t => t.addEventListener('click', () => tabs.forEach(o => {
    const on = o === t;
    o.setAttribute('aria-selected', on);
    document.getElementById(o.getAttribute('aria-controls')).hidden = !on;
  })));
  document.querySelectorAll('pre').forEach(pre => {
    const b = document.createElement('button');
    b.className = 'copy'; b.type = 'button'; b.textContent = T.copy;
    b.addEventListener('click', async () => {
      try { await navigator.clipboard.writeText(pre.querySelector('code').innerText); b.textContent = T.done; }
      catch { b.textContent = T.fail; }
      setTimeout(() => (b.textContent = T.copy), 1200);
    });
    pre.appendChild(b);
  });
})();
