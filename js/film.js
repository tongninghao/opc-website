/* Silent looping placeholder; a real documentary can use the same player. */
(() => {
  'use strict';
  const video = document.querySelector('#brand-film-video');
  const button = document.querySelector('.film-toggle');
  const status = document.querySelector('.film-status');
  if (!video || !button || !status) return;
  const label = button.querySelector('[data-film-label]');
  const icon = button.querySelector('[data-film-icon]');
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
  let visible = !('IntersectionObserver' in window);
  let userChoice = null;
  let failed = false;
  let request = 0;
  const wantsPlayback = () => !failed && visible && !document.hidden && (userChoice ?? !reduced.matches);

  function showState() {
    if (failed) {
      label.textContent = '短片暂不可播放';
      icon.textContent = '▶';
      return;
    }
    label.textContent = video.paused ? '播放预告' : '暂停预告';
    icon.textContent = video.paused ? '▶' : 'Ⅱ';
  }
  async function syncPlayback() {
    const current = ++request;
    if (!wantsPlayback()) {
      video.pause();
      showState();
      return;
    }
    try {
      await video.play();
      if (!wantsPlayback()) video.pause();
      if (current === request) status.textContent = '';
    } catch (error) {
      if (current === request && wantsPlayback() && error.name !== 'AbortError') {
        status.textContent = '轻点“播放预告”，观看设计中的品牌短片。';
      }
    }
    showState();
  }

  video.muted = true;
  video.controls = false;
  button.hidden = false;
  video.addEventListener('play', showState);
  video.addEventListener('pause', showState);
  const showError = () => {
    failed = true;
    video.pause();
    button.disabled = true;
    label.textContent = '短片暂不可播放';
    icon.textContent = '▶';
    status.textContent = '品牌纪录片正在设计中，稍后再来看看。';
  };
  video.addEventListener('error', showError);
  video.querySelectorAll('source').forEach(source => source.addEventListener('error', showError));
  button.addEventListener('click', () => {
    userChoice = video.paused;
    // The button is just below the picture and may be visible before 15% of it.
    if (userChoice) visible = true;
    syncPlayback();
  });
  reduced.addEventListener('change', () => {
    userChoice = null;
    syncPlayback();
  });
  document.addEventListener('visibilitychange', syncPlayback);
  window.addEventListener('pagehide', () => { ++request; video.pause(); });
  window.addEventListener('pageshow', syncPlayback);
  syncPlayback();
  if ('IntersectionObserver' in window) {
    const observer = new IntersectionObserver(entries => {
      visible = entries[0].isIntersecting && entries[0].intersectionRatio >= 0.15;
      syncPlayback();
    }, { threshold: 0.15 });
    observer.observe(video);
  }
})();
