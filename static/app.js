(() => {
  const $ = (id) => document.getElementById(id);
  const form = $('form'), sourceSel = $('source'), urlInput = $('url'), loadBtn = $('load'), status = $('status');
  const wrap = $('wrap'), video = $('video'), quality = $('quality'), subs = $('subs');
  const sizeLabel = $('size'), toast = $('toast'), historyList = $('history');

  const HISTORY_KEY = 'vp.history';
  const SIZE_KEY = 'vp.subSize';
  const BASE_SIZE = 1.4;
  let sources = [];
  let current = null;
  let subIndex = -1;
  let subSize = parseFloat(localStorage.getItem(SIZE_KEY)) || BASE_SIZE;
  let toastTimer;

  const setStatus = (text, error = false) => {
    status.textContent = text;
    status.classList.toggle('error', error);
  };

  const showToast = (text) => {
    toast.textContent = text;
    toast.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toast.classList.remove('show'), 1200);
  };

  const guessSource = (url) => {
    try {
      const host = new URL(url).hostname;
      if (/(^|\.)prehraj(to\.cz|\.to)$/.test(host)) return 'prehrajto';
      if (/(^|\.)bombuj\.(si|sk|tv)$/.test(host)) return 'bombuj';
    } catch {}
    return null;
  };

  async function loadSources() {
    sources = await (await fetch('/api/sources')).json();
    sourceSel.innerHTML = '<option value="" disabled>Zdroj…</option>' +
      sources.map((s) => `<option value="${s.id}">${s.name}</option>`).join('');
    sourceSel.value = sources.length === 1 ? sources[0].id : '';
    updatePlaceholder();
  }

  function updatePlaceholder() {
    const s = sources.find((x) => x.id === sourceSel.value);
    urlInput.placeholder = s ? `Odkaz z ${s.name}, napr. ${s.example}` : 'Najprv vyber zdroj';
  }

  async function resolve(source, url, { autoplay = true, resume = 0 } = {}) {
    loadBtn.disabled = true;
    setStatus('Hľadám video…');
    try {
      const res = await fetch('/api/resolve', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ source, url }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || 'Nepodarilo sa načítať video.');
      play(data, { autoplay, resume });
      setStatus('');
      const params = new URLSearchParams({ source, url });
      history.replaceState(null, '', '?' + params);
    } catch (e) {
      setStatus(e.message, true);
    } finally {
      loadBtn.disabled = false;
    }
  }

  function play(data, { autoplay, resume }) {
    current = data;
    wrap.classList.remove('empty');
    video.querySelectorAll('track').forEach((t) => t.remove());

    quality.innerHTML = data.streams.map((s, i) => `<option value="${i}">${s.label}</option>`).join('');
    quality.hidden = data.streams.length < 2;
    video.src = data.streams[0].url;

    data.subtitles.forEach((s, i) => {
      const track = document.createElement('track');
      track.kind = 'subtitles';
      track.label = s.label;
      track.srclang = s.lang || 'und';
      track.src = s.url;
      track.dataset.index = i;
      video.appendChild(track);
    });
    const def = data.subtitles.findIndex((s) => s.default);
    subs.innerHTML = '<option value="-1">Bez titulkov</option>' +
      data.subtitles.map((s, i) => `<option value="${i}">${s.label}</option>`).join('');
    subs.hidden = data.subtitles.length === 0;
    selectSubtitle(def);

    $('title').textContent = data.title;
    document.title = data.title + ' – Videos Play';
    const parts = [sources.find((s) => s.id === data.source)?.name, data.duration];
    if (data.expires) parts.push('odkaz platí do ' + new Date(data.expires * 1000).toLocaleString('sk-SK'));
    $('info').textContent = parts.filter(Boolean).join(' · ');

    if (resume > 5) video.addEventListener('loadedmetadata', () => { video.currentTime = resume; }, { once: true });
    if (autoplay) video.play().catch(() => {});
    saveHistory(data);
  }

  function selectSubtitle(index) {
    subIndex = index;
    applySubtitle();
    subs.value = String(index);
  }

  function applySubtitle() {
    [...video.textTracks].forEach((t, i) => {
      const mode = i === subIndex ? 'showing' : 'disabled';
      if (t.mode !== mode) t.mode = mode;
    });
  }

  function applySize(show) {
    subSize = Math.min(4, Math.max(0.6, Math.round(subSize * 10) / 10));
    localStorage.setItem(SIZE_KEY, subSize);
    document.documentElement.style.setProperty('--sub-size', subSize + 'em');
    const label = Math.round((subSize / BASE_SIZE) * 100) + ' %';
    sizeLabel.textContent = label;
    if (show) showToast('Titulky: ' + label);
  }

  const toggleFullscreen = () => (document.fullscreenElement ? document.exitFullscreen() : wrap.requestFullscreen());

  function getHistory() {
    try { return JSON.parse(localStorage.getItem(HISTORY_KEY)) || []; } catch { return []; }
  }

  function saveHistory(data) {
    const list = getHistory().filter((h) => h.url !== data.page_url);
    const prev = getHistory().find((h) => h.url === data.page_url);
    list.unshift({ url: data.page_url, source: data.source, title: data.title, at: Date.now(), pos: prev?.pos || 0 });
    localStorage.setItem(HISTORY_KEY, JSON.stringify(list.slice(0, 50)));
    renderHistory();
  }

  function savePosition() {
    if (!current || !video.duration) return;
    const list = getHistory();
    const item = list.find((h) => h.url === current.page_url);
    if (!item) return;
    item.pos = video.duration - video.currentTime < 30 ? 0 : Math.floor(video.currentTime);
    localStorage.setItem(HISTORY_KEY, JSON.stringify(list));
  }

  function renderHistory() {
    const fmt = (s) => `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;
    historyList.innerHTML = '';
    getHistory().forEach((h) => {
      const li = document.createElement('li');
      li.classList.toggle('active', current?.page_url === h.url);
      li.innerHTML = `<span></span><small></small>`;
      li.firstChild.textContent = h.title;
      li.lastChild.textContent = (h.pos ? 'pokračovať od ' + fmt(h.pos) + ' · ' : '') + new Date(h.at).toLocaleDateString('sk-SK');
      li.addEventListener('click', () => {
        sourceSel.value = h.source;
        urlInput.value = h.url;
        resolve(h.source, h.url, { resume: h.pos });
        window.scrollTo({ top: 0, behavior: 'smooth' });
      });
      historyList.appendChild(li);
    });
  }

  form.addEventListener('submit', (e) => {
    e.preventDefault();
    const url = urlInput.value.trim();
    if (!sourceSel.value) {
      const guessed = guessSource(url);
      if (!guessed) return setStatus('Vyber zdroj videa.', true);
      sourceSel.value = guessed;
    }
    const prev = getHistory().find((h) => h.url === url);
    resolve(sourceSel.value, url, { resume: prev?.pos || 0 });
  });

  sourceSel.addEventListener('change', updatePlaceholder);
  urlInput.addEventListener('input', () => {
    const guessed = guessSource(urlInput.value.trim());
    if (guessed && !sourceSel.value) { sourceSel.value = guessed; updatePlaceholder(); }
  });

  quality.addEventListener('change', () => {
    const t = video.currentTime, paused = video.paused;
    video.src = current.streams[quality.value].url;
    video.addEventListener('loadedmetadata', () => { video.currentTime = t; if (!paused) video.play(); }, { once: true });
  });
  subs.addEventListener('change', () => selectSubtitle(parseInt(subs.value, 10)));
  video.textTracks.addEventListener('addtrack', applySubtitle);
  video.textTracks.addEventListener('change', () => {
    const showing = [...video.textTracks].filter((t) => t.mode === 'showing');
    const picked = showing.length > 1 ? subIndex : [...video.textTracks].indexOf(showing[0]);
    if (picked !== subIndex) selectSubtitle(picked); else applySubtitle();
  });

  $('panel').addEventListener('click', (e) => {
    const b = e.target.closest('button');
    if (!b) return;
    if (b.id === 'fs') return toggleFullscreen();
    if (b.dataset.size) { subSize += parseFloat(b.dataset.size); applySize(true); }
  });
  $('clear').addEventListener('click', () => { localStorage.removeItem(HISTORY_KEY); renderHistory(); });

  video.addEventListener('dblclick', (e) => { e.preventDefault(); toggleFullscreen(); });
  video.addEventListener('pause', savePosition);
  video.addEventListener('timeupdate', () => { if (Math.floor(video.currentTime) % 10 === 0) savePosition(); });
  video.addEventListener('error', () => {
    if (current) setStatus('Video sa nepodarilo prehrať. Odkaz mohol vypršať – daj Načítať znova.', true);
  });
  window.addEventListener('beforeunload', savePosition);

  document.addEventListener('keydown', (e) => {
    if (e.target.matches('input, select, textarea') || !current) return;
    switch (e.key) {
      case 'f': case 'F': toggleFullscreen(); break;
      case ' ': e.preventDefault(); video.paused ? video.play() : video.pause(); break;
      case '+': case '=': subSize += 0.1; applySize(true); break;
      case '-': case '_': subSize -= 0.1; applySize(true); break;
      case 'ArrowRight': video.currentTime += 10; break;
      case 'ArrowLeft': video.currentTime -= 10; break;
      case 'c': case 'C': {
        const on = parseInt(subs.value, 10);
        const next = on >= 0 ? -1 : Math.max(0, current.subtitles.findIndex((s) => s.default));
        selectSubtitle(current.subtitles.length ? next : -1);
        showToast(next >= 0 ? 'Titulky: ' + current.subtitles[next].label : 'Titulky vypnuté');
        break;
      }
    }
  });

  applySize(false);
  renderHistory();
  loadSources().then(() => {
    const params = new URLSearchParams(location.search);
    if (params.get('url')) {
      sourceSel.value = params.get('source') || guessSource(params.get('url')) || '';
      urlInput.value = params.get('url');
      updatePlaceholder();
      const prev = getHistory().find((h) => h.url === urlInput.value);
      resolve(sourceSel.value, urlInput.value, { autoplay: false, resume: prev?.pos || 0 });
    }
  });
})();
