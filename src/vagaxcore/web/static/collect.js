/* "Buscar vagas agora" on Hoje, Vagas and Configurar: starts a collection and follows it to the end. */
(function () {
  function emptyResultText(st) {
    if (st.dropped > 0) {
      return `Coleta concluída: 0 vagas mantidas. As fontes trouxeram ${st.dropped}, mas os filtros descartaram todas. `
        + 'Em Configurar, reveja a área, os níveis, a modalidade e o tipo de contrato.';
    }
    return 'Coleta concluída: 0 vagas mantidas. As fontes não trouxeram nenhuma vaga. '
      + 'Em Configurar, veja quais estão marcadas ou tente de novo mais tarde.';
  }

  window.startVagaXcoreCollection = async function (btn, statusEl, onResults) {
    if (!statusEl) return;
    const finish = (text) => {
      if (btn) btn.disabled = false;
      statusEl.textContent = text;
      statusEl.scrollIntoView({ block: 'nearest' });
    };
    statusEl.hidden = false;
    statusEl.textContent = 'Iniciando coleta local de vagas...';
    if (btn) btn.disabled = true;
    try {
      const res = await fetch('/api/run', { method: 'POST' });
      const data = await res.json();
      if (!res.ok && res.status !== 409) {
        finish(data.error || 'Não foi possível iniciar a coleta.');
        return;
      }
      statusEl.textContent = 'Coletando e avaliando vagas nas fontes públicas. Isso pode levar 1 a 3 minutos...';
      statusEl.scrollIntoView({ block: 'nearest' });
      const poll = async () => {
        try {
          const stRes = await fetch('/api/run/status');
          if (!stRes.ok) throw new Error('status');
          const st = await stRes.json();
          if (st.running) {
            setTimeout(poll, 2000);
          } else if (!st.ok) {
            finish(st.error || 'Falha ao executar a coleta.');
          } else if (!st.kept) {
            finish(emptyResultText(st));
          } else {
            finish(`Coleta concluída: ${st.kept} vagas mantidas (${st.recommended} com Fit >= 75).`);
            onResults();
          }
        } catch (_err) {
          finish('Erro ao acompanhar o status da coleta.');
        }
      };
      setTimeout(poll, 1500);
    } catch (_err) {
      finish('Erro ao comunicar com o servidor local.');
    }
  };

  ['btn-run-now', 'btn-run-empty'].forEach((id) => {
    const el = document.getElementById(id);
    if (!el) return;
    el.addEventListener('click', () => {
      window.startVagaXcoreCollection(el, document.getElementById('run-status-msg'), () => window.location.reload());
    });
  });
})();
