const API = location.origin;

const noteEl = document.getElementById('note');
const ageEl = document.getElementById('age');
const sexEl = document.getElementById('sex');
const suggBtn = document.getElementById('btnSuggest');
const suggestionsEl = document.getElementById('suggestions');
const chosenEl = document.getElementById('chosen');
const validateBtn = document.getElementById('btnValidate');
const validationEl = document.getElementById('validation');
const payerEl = document.getElementById('payer');
const billBtn = document.getElementById('btnBill');
const billingEl = document.getElementById('billing');

let chosen = [];

function renderChosen() {
  chosenEl.innerHTML = '';
  chosen.forEach((c, idx) => {
    const div = document.createElement('div');
    div.className = 'chip';
    div.innerHTML = `<strong>${c.code}</strong> — ${c.title} <span class="small">(primary? ${idx===0?'yes':'no'})</span> <button data-i="${idx}">x</button>`;
    div.querySelector('button').onclick = (e) => {
      const i = parseInt(e.target.getAttribute('data-i'));
      chosen.splice(i,1);
      renderChosen();
    };
    chosenEl.appendChild(div);
  });
}

suggBtn.onclick = async () => {
  suggestionsEl.innerHTML = 'Loading...';
  const res = await fetch(`${API}/api/suggest`, {
    method: 'POST',
    headers: {'Content-Type':'application/json'},
    body: JSON.stringify({
      note: noteEl.value,
      age: ageEl.value ? parseInt(ageEl.value) : null,
      sex: sexEl.value || null
    })
  });
  const data = await res.json();
  suggestionsEl.innerHTML = '';
  (data.suggestions || []).forEach(s => {
    const div = document.createElement('div');
    div.className = 'suggestion';
    div.innerHTML = `<div class="code">${s.code} — ${s.title} <span class="badge">${Math.round(s.confidence*100)}%</span></div>
      <div class="small">${(s.rationale||[]).join(' • ')}</div>
      <button>Add</button>`;
    div.querySelector('button').onclick = () => {
      if (!chosen.find(x => x.code === s.code)) {
        chosen.push({code: s.code, title: s.title});
        renderChosen();
      }
    };
    suggestionsEl.appendChild(div);
  });
};

validateBtn.onclick = async () => {
  validationEl.innerHTML = 'Validating...';
  const res = await fetch(`${API}/api/validate`, {
    method: 'POST',
    headers: {'Content-Type':'application/json'},
    body: JSON.stringify({
      diagnoses: chosen.map(x=>x.code),
      age: ageEl.value ? parseInt(ageEl.value) : null,
      sex: sexEl.value || null
    })
  });
  const data = await res.json();
  const parts = [];
  (data.errors || []).forEach(e => parts.push(`<div class="error">❌ ${e.code||''} ${e.message}</div>`));
  (data.warnings || []).forEach(w => parts.push(`<div class="warn">⚠️ ${w.message}</div>`));
  if (parts.length === 0) parts.push('<div>✅ No validation issues.</div>');
  validationEl.innerHTML = parts.join('');
};

billBtn.onclick = async () => {
  billingEl.innerHTML = 'Generating...';
  const res = await fetch(`${API}/api/bill`, {
    method: 'POST',
    headers: {'Content-Type':'application/json'},
    body: JSON.stringify({
      diagnoses: chosen.map(x=>x.code),
      payer: payerEl.value || 'DEMO'
    })
  });
  const data = await res.json();
  const rows = (data.items||[]).map(x => `<tr><td>${x.billing_code}</td><td>${x.description}</td><td>${x.units}</td><td>${x.price.toFixed(2)}</td></tr>`).join('');
  const total = data.totals?.grand_total?.toFixed(2) ?? '0.00';
  billingEl.innerHTML = `<table class="table">
    <thead><tr><th>Billing Code</th><th>Description</th><th>Units</th><th>Price</th></tr></thead>
    <tbody>${rows}</tbody>
    <tfoot><tr><th colspan="3">Grand Total</th><th>${total}</th></tr></tfoot>
  </table>`;
};
