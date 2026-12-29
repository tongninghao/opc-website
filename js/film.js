/* Native playback controls plus an explicit way to turn sound on. */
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
  let resume = !reduced.matches && !window.navigator?.connection?.saveData;
  let failed = false;

  function showState() {
    const silent = video.muted || video.volume === 0;
    label.textContent = failed ? '重新加载' : video.paused ? '有声播放' : silent ? '开启声音' : '静音';
    icon.textContent = failed ? '↻' : video.paused ? '▶' : silent ? '♪' : '−';
  }

  async function play() {
    try {
      await video.play();
      if (!visible || document.hidden) video.pause();
    } catch (error) {
      if (!failed && error.name !== 'AbortError') {
        resume = false;
        status.textContent = '轻点播放按钮，观看完整影片。';
      }
      showState();
    }
  }
  function syncPlayback() {
    if (failed) return;
    if (!visible || document.hidden) {
      video.pause();
    } else if (resume && video.paused && !video.ended) {
      return play();
    }
  }

  video.muted = true;
  video.controls = true;
  button.hidden = false;
  video.addEventListener('play', () => {
    resume = true;
    status.textContent = '';
    showState();
  });
  video.addEventListener('pause', () => {
    if (visible && !document.hidden && video.paused) resume = false;
    showState();
  });
  video.addEventListener('ended', () => { resume = false; showState(); });
  video.addEventListener('volumechange', showState);
  const showError = () => {
    failed = true;
    video.pause();
    status.textContent = '影片加载失败，请检查网络后重试。';
    showState();
  };
  video.addEventListener('error', showError);
  video.querySelectorAll('source').forEach(source => source.addEventListener('error', showError));
  button.addEventListener('click', () => {
    if (failed) {
      failed = false;
      video.load();
    }
    const start = video.paused;
    video.muted = !start && !video.muted && video.volume !== 0;
    if (!video.muted && video.volume === 0) video.volume = 1;
    showState();
    if (start) {
      visible = true;
      return play();
    }
  });
  reduced.addEventListener('change', () => {
    if (reduced.matches) {
      resume = false;
      video.pause();
    }
  });
  document.addEventListener('visibilitychange', syncPlayback);
  window.addEventListener('pagehide', () => video.pause());
  window.addEventListener('pageshow', syncPlayback);
  showState();
  syncPlayback();
  if ('IntersectionObserver' in window) {
    const observer = new IntersectionObserver(entries => {
      visible = entries[0].isIntersecting && entries[0].intersectionRatio >= 0.15;
      syncPlayback();
    }, { threshold: 0.15 });
    observer.observe(video);
  }
})();
