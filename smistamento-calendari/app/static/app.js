(function () {
  const csrf = document.querySelector('meta[name=csrf]').content;

  // Filtri testuali su select e liste di checkbox
  document.querySelectorAll('.filtro-lista, .filtro-check').forEach(inp => {
    inp.addEventListener('input', () => {
      const t = inp.value.toLowerCase();
      const box = document.getElementById(inp.dataset.target);
      box.querySelectorAll(inp.classList.contains('filtro-lista') ? 'option' : 'label').forEach(el => {
        el.style.display = el.textContent.toLowerCase().includes(t) ? '' : 'none';
      });
    });
    inp.addEventListener('keydown', e => { if (e.key === 'Enter') e.preventDefault(); });
  });
  document.querySelectorAll('[data-tutti],[data-nessuno]').forEach(a => {
    a.addEventListener('click', e => {
      e.preventDefault();
      const nome = a.dataset.tutti || a.dataset.nessuno, on = !!a.dataset.tutti;
      document.querySelectorAll(`input[name="${nome}"]`).forEach(c => {
        if (c.closest('label').style.display !== 'none') c.checked = on;
      });
    });
  });

  // Flag consegna riga per riga
  const nCons = document.getElementById('n-cons'), nDa = document.getElementById('n-da');
  document.querySelectorAll('.flag-cons').forEach(cb => {
    cb.addEventListener('change', async () => {
      const tr = cb.closest('tr'), fd = new FormData();
      fd.append('csrf', csrf); fd.append('matricola', tr.dataset.m); fd.append('valore', cb.checked ? '1' : '0');
      cb.disabled = true;
      try {
        const r = await fetch('/consegna', { method: 'POST', body: fd, headers: { 'X-Requested-With': 'fetch' } });
        const j = await r.json();
        if (!j.ok) throw new Error();
        tr.classList.toggle('fatto', cb.checked);
        const q = tr.querySelector('.quando');
        q.textContent = cb.checked && j.consegnato_il ? `${j.consegnato_il.slice(8,10)}/${j.consegnato_il.slice(5,7)} ${j.da || ''}` : '';
        if (nCons) { const d = cb.checked ? 1 : -1; nCons.textContent = +nCons.textContent + d; nDa.textContent = +nDa.textContent - d; }
      } catch (e) { cb.checked = !cb.checked; alert('Salvataggio non riuscito: ricarica la pagina.'); }
      cb.disabled = false;
    });
  });

  // Selezione multipla
  const selT = document.getElementById('sel-tutti'), nSel = document.getElementById('n-sel');
  const conta = () => { if (nSel) nSel.textContent = document.querySelectorAll('.sel:checked').length; };
  document.querySelectorAll('.sel').forEach(c => c.addEventListener('change', conta));
  if (selT) selT.addEventListener('change', () => { document.querySelectorAll('.sel').forEach(c => c.checked = selT.checked); conta(); });
  const fm = document.getElementById('form-massa');
  if (fm) fm.addEventListener('submit', e => { if (!document.querySelectorAll('.sel:checked').length) { e.preventDefault(); alert('Seleziona almeno un iscritto.'); } });
})();
