/* "Buscar vagas agora" on Hoje and Vagas: starts a collection and reloads the page when it ends. */
(function () {
  async function triggerRun(btn) {
    const statusEl = document.getElementById('run-status-msg');
    if (!statusEl) return;
    statusEl.hidden = false;
    statusEl.textContent = 'Iniciando coleta local de vagas...';
    if (btn) btn.disabled = true;
    try {
      const res = await fetch('/api/run', { method: 'POST' });
      const data = await res.json();
      if (!res.ok && res.status !== 409) {
        statusEl.textContent = data.error || 'Não foi possível iniciar a coleta.';
        if (btn) btn.disabled = false;
        return;
      }
      statusEl.textContent = 'Coletando e avaliando vagas nas fontes públicas. A página será atualizada ao concluir...';
      const poll = async () => {
        try {
          const stRes = await fetch('/api/run/status');
          if (!stRes.ok) {
            if (btn) btn.disabled = false;
            return;
          }
          const st = await stRes.json();
          if (st.running) {
            setTimeout(poll, 2000);
            return;
          }
          if (btn) btn.disabled = false;
          if (st.ok) {
            statusEl.textContent = `Coleta concluída: ${st.kept} vagas mantidas (${st.recommended} com Fit >= 75). Atualizando...`;
            window.location.reload();
          } else {
            statusEl.textContent = st.error || 'Falha ao executar a coleta.';
          }
        } catch (_err) {
          if (btn) btn.disabled = false;
          statusEl.textContent = 'Erro ao acompanhar o status da coleta.';
        }
      };
      setTimeout(poll, 1500);
    } catch (_err) {
      if (btn) btn.disabled = false;
      statusEl.textContent = 'Erro ao comunicar com o servidor local.';
    }
  }
  ['btn-run-now', 'btn-run-empty'].forEach((id) => {
    const el = document.getElementById(id);
    if (el) el.addEventListener('click', () => triggerRun(el));
  });
})();
