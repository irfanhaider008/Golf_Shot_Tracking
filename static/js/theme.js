/** Dark mode toggle — persists preference in localStorage */

(function () {
  const STORAGE_KEY = 'golf-tracker-theme';
  const html = document.documentElement;
  const toggle = document.getElementById('themeToggle');

  function applyTheme(theme) {
    html.setAttribute('data-theme', theme);
    localStorage.setItem(STORAGE_KEY, theme);
  }

  const saved = localStorage.getItem(STORAGE_KEY);
  if (saved === 'dark' || saved === 'light') {
    applyTheme(saved);
  } else if (window.matchMedia('(prefers-color-scheme: dark)').matches) {
    applyTheme('dark');
  }

  if (toggle) {
    toggle.addEventListener('click', () => {
      const current = html.getAttribute('data-theme') || 'light';
      applyTheme(current === 'dark' ? 'light' : 'dark');
    });
  }

  const navToggle = document.getElementById('navToggle');
  const navbarLinks = document.getElementById('navbarLinks');
  if (navToggle && navbarLinks) {
    navToggle.addEventListener('click', () => {
      navbarLinks.classList.toggle('open');
    });
  }
})();
