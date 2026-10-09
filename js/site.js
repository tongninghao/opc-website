/* Small progressive enhancements; all content and links work without JavaScript. */
(() => {
  'use strict';
  const header = document.querySelector('.site-header');
  const menu = document.querySelector('#site-nav');
  const toggle = document.querySelector('.nav-toggle');
  const groups = [...document.querySelectorAll('.nav-group')];
  const narrow = window.matchMedia('(max-width: 900px)');

  function closeGroups(except = null) {
    groups.forEach(group => { if (group !== except) group.open = false; });
  }

  function setMenu(open, restoreFocus = false) {
    if (!toggle || !menu) return;
    const expanded = narrow.matches && open;
    toggle.setAttribute('aria-expanded', String(expanded));
    toggle.querySelector('[data-menu-label]').textContent = expanded ? '关闭' : '菜单';
    menu.classList.toggle('is-open', expanded);
    menu.hidden = narrow.matches && !expanded;
    if (!expanded) closeGroups();
    if (restoreFocus) toggle.focus();
  }

  if (header && menu && toggle) {
    const syncViewport = () => {
      const focusWillHide = narrow.matches && menu.contains(document.activeElement);
      toggle.hidden = !narrow.matches;
      setMenu(false, focusWillHide);
    };
    syncViewport();
    narrow.addEventListener('change', syncViewport);
    toggle.addEventListener('click', () => {
      setMenu(toggle.getAttribute('aria-expanded') !== 'true');
    });
    document.addEventListener('click', event => {
      if (!header.contains(event.target)) setMenu(false);
      groups.forEach(group => { if (!group.contains(event.target)) group.open = false; });
    });
    document.addEventListener('keydown', event => {
      if (event.key !== 'Escape') return;
      const openGroup = groups.find(group => group.open);
      if (openGroup) {
        closeGroups();
        openGroup.querySelector('summary').focus();
      } else if (toggle.getAttribute('aria-expanded') === 'true') {
        setMenu(false, true);
      }
    });
    header.addEventListener('focusout', event => {
      if (event.relatedTarget && !header.contains(event.relatedTarget)) setMenu(false);
      groups.forEach(group => {
        if (event.relatedTarget && !group.contains(event.relatedTarget)) group.open = false;
      });
    });
    menu.addEventListener('click', event => {
      if (event.target.closest('a')) setMenu(false);
    });
    window.addEventListener('pageshow', syncViewport);
    groups.forEach(group => group.addEventListener('toggle', () => {
      if (group.open) closeGroups(group);
    }));
  }

  // Preserve links saved from V4 without using hidden full-screen scenes.
  function resolveLegacyLink() {
    if (document.body.dataset.page !== 'home') return;
    const routes = { '#about': 'about.html', '#flagship': 'flagship.html' };
    const destination = routes[window.location.hash];
    if (destination) {
      const url = new URL(destination, window.location.href);
      if (document.body.dataset.build) url.searchParams.set('v', document.body.dataset.build);
      window.location.replace(url);
    }
  }
  resolveLegacyLink();
  window.addEventListener('hashchange', resolveLegacyLink);

  const copyButton = document.querySelector('[data-copy]');
  const status = document.querySelector('.copy-status');
  if (copyButton && status) {
    copyButton.hidden = false;
    copyButton.addEventListener('click', async () => {
      try {
        if (!navigator.clipboard || !window.isSecureContext) throw new Error('Clipboard unavailable');
        await navigator.clipboard.writeText(copyButton.dataset.copy);
        status.textContent = '微信号已复制，可在微信中搜索添加。';
      } catch {
        status.textContent = '暂时无法自动复制，请长按或选中微信号 Boobe_bb 复制。';
      }
    });
  }

  // A fixed allowlist keeps URL input out of page markup and mail headers.
  const interests = {
    'gift': '礼赠系列', 'gift-loquat': '枇杷礼盒', 'gift-bayberry': '杨梅礼盒',
    'gift-zongzi': '粽子礼盒', 'gift-mooncake': '月饼礼盒',
    'gift-dendrobium': '石斛礼盒', 'gift-pork': '猪油渣礼盒'
  };
  const interestKey = new URLSearchParams(window.location.search).get('interest');
  const interest = Object.hasOwn(interests, interestKey) ? interests[interestKey] : null;
  const note = document.querySelector('#interest-note');
  const email = document.querySelector('#email-brief');
  if (note && email && interest) {
    note.hidden = false;
    note.textContent = `你正在了解：${interest}`;
    const subject = `童寧號 | ${interest}交流`;
    const body = `你好，我想交流${interest}的想法。\n\n使用场景：\n数量设想：\n预算方向：\n时间安排：\n其他想法：\n`;
    email.href = `mailto:tongninghao@gmail.com?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
  }
})();
