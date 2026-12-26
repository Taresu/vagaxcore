/* "Buscar vagas agora" on Hoje, Vagas and Configurar: tracks background runs across every page. */
(function () {
  const NOTICE_KEY = 'vagaxcore-collection-notice';
  const SEEN_KEY = 'vagaxcore-seen-run';
  const RELOAD_PATHS = new Set(['/', '/vagas', '/mercado']);

  const baseTitle = document.title;
  let pollTimer = null;
  let wasRunning = false;
  let activeRun = null;
  let statusEpoch = 0;

  function resultText(st) {
    if (!st.kept) return emptyResultText(st);
    const kept = st.kept === 1 ? '1 vaga mantida' : `${st.kept} vagas mantidas`;
    return `Coleta concluída: ${kept} (${st.recommended} com Fit >= 75).`;
  }

  function emptyResultText(st) {
    if (st.dropped > 0) {
      return `Coleta concluída: 0 vagas mantidas. As fontes trouxeram ${st.dropped}, mas os filtros descartaram todas. `
        + 'Em Configurar, reveja a área, os níveis, a modalidade e o tipo de contrato.';
    }
    return 'Coleta concluída: 0 vagas mantidas. As fontes não trouxeram nenhuma vaga. '
      + 'Em Configurar, veja quais estão marcadas ou tente de novo mais tarde.';
  }

  function runKey(st) {
    return st && st.finished_at ? `${st.run_id || 0}|${st.started_at || ''}|${st.finished_at}` : '';
  }

  function getSeenRun() {
    try {
      return window.localStorage.getItem(SEEN_KEY) || '';
    } catch (_err) {
      return '';
    }
  }

  function markSeenRun(st) {
    const key = runKey(st);
    if (!key) return;
    try {
      window.localStorage.setItem(SEEN_KEY, key);
    } catch (_err) { /* Ignore storage restrictions. */ }
  }

  function clearPoll() {
    if (pollTimer !== null) {
      clearTimeout(pollTimer);
      pollTimer = null;
    }
  }

  function schedulePoll(delayMs) {
    clearPoll();
    pollTimer = setTimeout(pollStatus, delayMs);
  }

  function setRunButtonsDisabled(disabled) {
    document.querySelectorAll('#btn-run-now, #btn-run-empty, #btn-run-from-setup, [data-run-trigger]').forEach((el) => {
      el.disabled = disabled;
    });
    if (activeRun && activeRun.btn) {
      activeRun.btn.disabled = disabled;
    }
  }

  function bannerEl() {
    return document.getElementById('collect-banner');
  }

  function hideBanner() {
    const el = bannerEl();
    if (!el) return;
    el.hidden = true;
    el.replaceChildren();
    el.className = 'collect-banner';
  }

  function renderRunningBanner() {
    const el = bannerEl();
    if (el) {
      el.className = 'collect-banner collect-banner-running';
      const msg = document.createElement('span');
      const dot = document.createElement('span');
      dot.className = 'collect-dot';
      dot.setAttribute('aria-hidden', 'true');
      msg.append(
        dot,
        'Buscando e avaliando vagas em segundo plano… Você pode navegar por outras telas; avisaremos quando terminar.'
      );
      el.replaceChildren(msg);
      el.hidden = false;
    }
    document.title = `⏳ ${baseTitle}`;
  }

  function renderFinishedBanner(st) {
    const el = bannerEl();
    if (!el) return;
    const isOk = Boolean(st.ok);
    const text = isOk ? resultText(st) : (st.error || 'Falha ao executar a coleta.');
    el.className = isOk ? 'collect-banner collect-banner-done' : 'collect-banner collect-banner-error';

    const msg = document.createElement('span');
    msg.textContent = text;

    const actions = document.createElement('div');
    actions.className = 'collect-banner-actions';

    if (isOk) {
      if (RELOAD_PATHS.has(window.location.pathname)) {
        const refreshBtn = document.createElement('button');
        refreshBtn.type = 'button';
        refreshBtn.className = 'btn btn-sm btn-primary';
        refreshBtn.textContent = 'Atualizar página';
        refreshBtn.addEventListener('click', () => {
          markSeenRun(st);
          window.location.reload();
        });
        actions.append(refreshBtn);
      } else {
        const link = document.createElement('a');
        link.className = 'btn btn-sm btn-primary';
        link.setAttribute('href', '/vagas');
        link.textContent = 'Ver vagas';
        link.addEventListener('click', () => markSeenRun(st));
        actions.append(link);
      }
    }

    const closeBtn = document.createElement('button');
    closeBtn.type = 'button';
    closeBtn.className = 'btn btn-sm';
    closeBtn.textContent = 'Fechar';
    closeBtn.addEventListener('click', () => {
      markSeenRun(st);
      hideBanner();
    });
    actions.append(closeBtn);

    el.replaceChildren(msg, actions);
    el.hidden = false;
  }

  function notifyBrowser(st) {
    if (!('Notification' in window) || Notification.permission !== 'granted' || !document.hidden) {
      return;
    }
    const isOk = Boolean(st.ok);
    const title = isOk ? 'VagaXcore — Coleta concluída' : 'VagaXcore — Erro na coleta';
    const body = isOk ? resultText(st) : (st.error || 'Falha ao executar a coleta.');
    try {
      new Notification(title, { body });
    } catch (_err) { /* Ignore blocked notifications. */ }
  }

  function applyStatus(st) {
    if (!st || typeof st !== 'object') return;
    if (activeRun && activeRun.starting) return;
    if (
      activeRun
      && activeRun.expectedRunId
      && !st.running
      && st.ok !== null
      && Number(st.run_id || 0) < activeRun.expectedRunId
    ) {
      return;
    }
    if (st.generated_at) {
      const genEl = document.getElementById('nav-generated-at');
      if (genEl) {
        genEl.textContent = st.generated_at;
      } else {
        const headerStatus = document.querySelector('.tab-status');
        if (headerStatus) {
          const ver = headerStatus.dataset.version ? `${headerStatus.dataset.version} · ` : '';
          headerStatus.textContent = `${ver}${st.generated_at}`;
        }
      }
    }

    if (st.running) {
      wasRunning = true;
      setRunButtonsDisabled(true);
      renderRunningBanner();
      if (activeRun && activeRun.statusEl) {
        activeRun.statusEl.hidden = false;
        activeRun.statusEl.textContent = 'Coletando e avaliando vagas nas fontes públicas. Isso pode levar 1 a 3 minutos...';
      }
      schedulePoll(2000);
      return;
    }

    clearPoll();
    setRunButtonsDisabled(false);

    if (activeRun) {
      const run = activeRun;
      activeRun = null;
      const finishedRunning = wasRunning;
      wasRunning = false;
      markSeenRun(st);
      hideBanner();

      if (finishedRunning && document.hidden) {
        document.title = `${st.ok ? '✓' : '⚠'} ${baseTitle}`;
        notifyBrowser(st);
      } else {
        document.title = baseTitle;
      }

      if (run.statusEl) {
        run.statusEl.hidden = false;
        if (st.ok === true) {
          run.statusEl.textContent = resultText(st);
        } else if (st.ok === false) {
          run.statusEl.textContent = st.error || 'Falha ao executar a coleta.';
        } else {
          run.statusEl.textContent = 'O servidor local foi reiniciado durante a coleta. Clique em "Buscar vagas agora" para continuar (as fontes já coletadas seguem em cache).';
        }
        run.statusEl.scrollIntoView({ block: 'nearest' });
      }
      if (st.ok === true && typeof run.onEnd === 'function') {
        run.onEnd(st);
      }
      return;
    }

    const key = runKey(st);
    if (key && getSeenRun() !== key) {
      if (wasRunning) {
        wasRunning = false;
        if (document.hidden) {
          document.title = `${st.ok ? '✓' : '⚠'} ${baseTitle}`;
          notifyBrowser(st);
        } else {
          document.title = baseTitle;
        }
      } else {
        document.title = baseTitle;
      }
      renderFinishedBanner(st);
      return;
    }

    wasRunning = false;
    document.title = baseTitle;
    hideBanner();
  }

  async function pollStatus() {
    if (window.location.protocol === 'file:') return;
    const epoch = statusEpoch;
    try {
      const stRes = await fetch('/api/run/status');
      if (epoch !== statusEpoch) return;
      if (!stRes.ok) {
        if (activeRun && activeRun.statusEl) {
          const statusEl = activeRun.statusEl;
          activeRun = null;
          setRunButtonsDisabled(false);
          statusEl.textContent = 'Erro ao acompanhar o status da coleta.';
        }
        return;
      }
      const st = await stRes.json();
      if (epoch !== statusEpoch) return;
      applyStatus(st);
    } catch (_err) {
      if (epoch !== statusEpoch) return;
      if (activeRun && activeRun.statusEl) {
        const statusEl = activeRun.statusEl;
        activeRun = null;
        setRunButtonsDisabled(false);
        statusEl.textContent = 'Erro ao acompanhar o status da coleta.';
      }
    }
  }

  window.startVagaXcoreCollection = async function (btn, statusEl, onEnd) {
    if (!statusEl) return;
    if ('Notification' in window && Notification.permission === 'default') {
      try {
        const maybePromise = Notification.requestPermission();
        if (maybePromise && typeof maybePromise.catch === 'function') {
          maybePromise.catch(() => {});
        }
      } catch (_err) { /* Ignore notification permission errors. */ }
    }

    statusEpoch += 1;
    clearPoll();
    activeRun = { btn, statusEl, onEnd, starting: true, expectedRunId: 0 };
    statusEl.hidden = false;
    statusEl.textContent = 'Iniciando coleta local de vagas...';
    setRunButtonsDisabled(true);

    try {
      const res = await fetch('/api/run', { method: 'POST' });
      const data = await res.json();
      if (!res.ok && res.status !== 409) {
        activeRun = null;
        setRunButtonsDisabled(false);
        statusEl.textContent = data.error || 'Não foi possível iniciar a coleta.';
        statusEl.scrollIntoView({ block: 'nearest' });
        return;
      }
      activeRun.starting = false;
      activeRun.expectedRunId = Number(data.run_id || 0);
      wasRunning = true;
      renderRunningBanner();
      statusEl.textContent = 'Coletando e avaliando vagas nas fontes públicas. Isso pode levar 1 a 3 minutos...';
      statusEl.scrollIntoView({ block: 'nearest' });
      schedulePoll(1000);
    } catch (_err) {
      activeRun = null;
      setRunButtonsDisabled(false);
      statusEl.textContent = 'Erro ao comunicar com o servidor local.';
      statusEl.scrollIntoView({ block: 'nearest' });
    }
  };

  // Hoje and Vagas reload to list what is saved now; the result has to outlive the reload.
  function reloadWithNotice(statusEl) {
    try {
      sessionStorage.setItem(NOTICE_KEY, statusEl.textContent);
    } catch (_err) { /* Without storage the page still reloads, only without the notice. */ }
    window.location.reload();
  }

  document.addEventListener('visibilitychange', () => {
    if (!document.hidden && !wasRunning && document.title !== baseTitle) {
      document.title = baseTitle;
    }
  });

  function init() {
    const pageStatus = document.getElementById('run-status-msg');
    if (pageStatus) {
      try {
        const notice = sessionStorage.getItem(NOTICE_KEY);
        sessionStorage.removeItem(NOTICE_KEY);
        if (notice) {
          pageStatus.textContent = notice;
          pageStatus.hidden = false;
        }
      } catch (_err) { /* No storage, no notice. */ }
    }

    ['btn-run-now', 'btn-run-empty'].forEach((id) => {
      const el = document.getElementById(id);
      if (!el) return;
      el.addEventListener('click', () => {
        window.startVagaXcoreCollection(el, pageStatus, () => reloadWithNotice(pageStatus));
      });
    });

    if (window.location.protocol !== 'file:') {
      const epoch = statusEpoch;
      fetch('/api/run/status')
        .then((res) => (res.ok ? res.json() : null))
        .then((st) => {
          if (st && epoch === statusEpoch && !activeRun) applyStatus(st);
        })
        .catch(() => { /* Remote access or offline: keep silent. */ });
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
