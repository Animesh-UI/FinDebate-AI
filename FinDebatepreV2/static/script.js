/* ============================================================
   FinDebate AI — Premium Script
   Features: Debate, History, Copy Report, Quick Tickers,
             Loading Stages, Verdict Parsing, Chart Theming
   ============================================================ */

const HISTORY_KEY = 'findebate_history';
let currentTicker = '';
let currentResult = null;

// ── Utilities ──────────────────────────────────────────────

function setTicker(val) {
  document.getElementById('ticker').value = val;
  document.getElementById('ticker').focus();
}

function scrollToHistory() {
  const el = document.getElementById('historyBlock');
  if (el) el.scrollIntoView({ behavior: 'smooth' });
}

function showToast(msg, duration = 3000) {
  const t = document.getElementById('toast');
  t.textContent = msg;
  t.classList.remove('hidden');
  setTimeout(() => t.classList.add('hidden'), duration);
}

function el(id) { return document.getElementById(id); }

function markdownToHtml(text) {
  if (!text) return '';
  return text
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/^### (.+)$/gm, '<h3>$1</h3>')
    .replace(/^## (.+)$/gm, '<h2>$1</h2>')
    .replace(/^# (.+)$/gm, '<h1>$1</h1>')
    .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.+?)\*/g, '<em>$1</em>')
    .replace(/^- (.+)$/gm, '<li>$1</li>')
    .replace(/(<li>.*<\/li>)/gs, '<ul>$1</ul>')
    .replace(/^---$/gm, '<hr>')
    .replace(/\n{2,}/g, '</p><p>')
    .replace(/^(?!<[hulo]|<p|<hr)(.+)$/gm, '<p>$1</p>')
    .replace(/<p><\/p>/g, '');
}

// Extract verdict metadata from moderator text
function parseVerdictMeta(text) {
  const meta = { rec: '—', conf: '—', risk: '—', alloc: '—' };
  if (!text) return meta;

  const recMatch = text.match(/Recommendation:\s*(BUY|SELL|HOLD)/i);
  if (recMatch) meta.rec = recMatch[1].toUpperCase();

  const confMatch = text.match(/Confidence Score:\s*(\d+(?:\.\d+)?(?:\/10)?)/i);
  if (confMatch) meta.conf = confMatch[1].includes('/') ? confMatch[1] : confMatch[1] + '/10';

  const riskMatch = text.match(/Risk Level[:\s]+(LOW|MEDIUM|HIGH)/i);
  if (riskMatch) meta.risk = riskMatch[1].toUpperCase();

  const allocMatch = text.match(/Suggested Allocation[:\s]+(\d+(?:-\d+)?%[^<\n]*)/i);
  if (allocMatch) meta.alloc = allocMatch[1].trim().split(' ')[0];

  return meta;
}

// ── History ────────────────────────────────────────────────

function loadHistory() {
  try {
    return JSON.parse(localStorage.getItem(HISTORY_KEY)) || [];
  } catch { return []; }
}

function saveHistory(entry) {
  const hist = loadHistory();
  const existing = hist.findIndex(h => h.ticker === entry.ticker);
  if (existing >= 0) hist.splice(existing, 1);
  hist.unshift(entry);
  if (hist.length > 12) hist.pop();
  localStorage.setItem(HISTORY_KEY, JSON.stringify(hist));
}

function clearHistory() {
  localStorage.removeItem(HISTORY_KEY);
  renderHistory();
  showToast('History cleared');
}

function renderHistory() {
  const hist = loadHistory();
  const container = el('historyItems');
  if (!hist.length) {
    container.innerHTML = '<span style="color:var(--text-3);font-size:0.8rem;">No recent analyses</span>';
    return;
  }
  container.innerHTML = hist.map(h => {
    const recClass = (h.rec || '').toLowerCase();
    const time = h.time ? new Date(h.time).toLocaleDateString('en-US', { month:'short', day:'numeric' }) : '';
    return `
      <div class="history-pill" onclick="replayHistory('${h.ticker}')">
        <span class="hist-tick">${h.ticker}</span>
        ${h.rec ? `<span class="hist-rec ${recClass}">${h.rec}</span>` : ''}
        ${time ? `<span class="hist-time">${time}</span>` : ''}
      </div>
    `;
  }).join('');
}

function replayHistory(ticker) {
  setTicker(ticker);
  startDebate();
}

// ── Loading Stages ─────────────────────────────────────────

let stageTimer = null;
function animateStages() {
  const stages = ['st1','st2','st3','st4','st5'];
  let i = 0;
  // Reset
  stages.forEach(id => {
    const s = el(id);
    if (s) {
      s.classList.remove('active-stage');
      const dot = s.querySelector('.sdot');
      if (dot) { dot.classList.remove('on','done'); }
    }
  });
  // Activate first
  const activate = (idx) => {
    if (idx > 0) {
      const prev = el(stages[idx-1]);
      if (prev) {
        prev.classList.remove('active-stage');
        const dot = prev.querySelector('.sdot');
        if (dot) { dot.classList.remove('on'); dot.classList.add('done'); }
      }
    }
    if (idx >= stages.length) return;
    const cur = el(stages[idx]);
    if (cur) {
      cur.classList.add('active-stage');
      const dot = cur.querySelector('.sdot');
      if (dot) dot.classList.add('on');
    }
  };
  activate(0);
  stageTimer = setInterval(() => {
    i++;
    if (i >= stages.length) { clearInterval(stageTimer); return; }
    activate(i);
  }, 2200);
}

function clearStageAnimation() {
  if (stageTimer) clearInterval(stageTimer);
}

// ── Main Debate ────────────────────────────────────────────

async function startDebate() {
  const tickerInput = document.getElementById('ticker');
  const ticker = tickerInput.value.trim().toUpperCase();
  if (!ticker) {
    tickerInput.focus();
    showToast('Please enter a ticker symbol');
    return;
  }

  currentTicker = ticker;
  el('launchBtn').disabled = true;

  // Show loading
  el('errorBox').classList.add('hidden');
  el('resultsSection').classList.add('hidden');
  el('loadingSection').classList.remove('hidden');
  el('loadingTicker').textContent = ticker;

  animateStages();

  try {
    const res = await fetch('/analyze', {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: `ticker=${encodeURIComponent(ticker)}`
    });

    const data = await res.json();

    clearStageAnimation();
    el('loadingSection').classList.add('hidden');
    el('launchBtn').disabled = false;

    if (data.error) {
      el('errorBox').textContent = `⚠ ${data.error}`;
      el('errorBox').classList.remove('hidden');
      return;
    }

    currentResult = data;
    renderResults(ticker, data);

  } catch (err) {
    clearStageAnimation();
    el('loadingSection').classList.add('hidden');
    el('launchBtn').disabled = false;
    el('errorBox').textContent = `⚠ Network error — please try again.`;
    el('errorBox').classList.remove('hidden');
    console.error(err);
  }
}

// ── Render Results ─────────────────────────────────────────

function renderResults(ticker, data) {
  const result = data.result;

  // Header
  el('resTicker').textContent = ticker;

  // Verdict
  const mod = result.moderator || '';
  const meta = parseVerdictMeta(mod);

  const recEl = el('verdictRec');
  recEl.textContent = meta.rec;
  recEl.className = 'verdict-rec ' + (meta.rec === 'BUY' ? 'buy' : meta.rec === 'SELL' ? 'sell' : 'hold');

  el('verdictConf').textContent = meta.conf;
  el('verdictRisk').textContent = meta.risk;
  el('verdictAlloc').textContent = meta.alloc;
  el('verdictBody').innerHTML = markdownToHtml(mod);

  // Agent bodies
  el('bullContent').innerHTML = markdownToHtml(result.bull);
  el('bearContent').innerHTML = markdownToHtml(result.bear);
  el('quantContent').innerHTML = markdownToHtml(result.quant);
  el('sentimentContent').innerHTML = markdownToHtml(result.sentiment);
  el('riskContent').innerHTML = markdownToHtml(result.risk);

  // Chart
  renderChart(data.graphJSON, ticker);

  // Chart note
  el('chartNote').textContent = `${ticker} · Powered by Yahoo Finance`;

  // Show & animate
  const section = el('resultsSection');
  section.classList.remove('hidden');
  section.querySelectorAll('.a-card, .verdict-card, .chart-card').forEach((card, i) => {
    card.style.opacity = '0';
    card.style.transform = 'translateY(16px)';
    setTimeout(() => {
      card.style.transition = 'all 0.4s ease';
      card.style.opacity = '1';
      card.style.transform = 'translateY(0)';
    }, i * 80);
  });

  section.scrollIntoView({ behavior: 'smooth', block: 'start' });

  // Save to history
  saveHistory({ ticker, rec: meta.rec, time: Date.now() });
  renderHistory();
}

// ── Chart ──────────────────────────────────────────────────

function renderChart(graphJSON, ticker) {
  try {
    const graph = JSON.parse(graphJSON);

    // Style the trace
    if (graph.data && graph.data[0]) {
      const trace = graph.data[0];
      trace.line = { color: '#63b3ed', width: 2 };
      trace.fill = 'tozeroy';
      trace.fillcolor = 'rgba(99,179,237,0.07)';
      trace.name = ticker;
    }

    const layout = {
      ...graph.layout,
      paper_bgcolor: 'transparent',
      plot_bgcolor:  'transparent',
      margin: { t: 16, r: 16, b: 48, l: 56 },
      font: { family: 'DM Sans, sans-serif', color: '#8fa3b8', size: 11 },
      xaxis: {
        ...(graph.layout.xaxis || {}),
        gridcolor: 'rgba(255,255,255,0.05)',
        linecolor: 'rgba(255,255,255,0.08)',
        tickcolor: 'rgba(255,255,255,0.08)',
      },
      yaxis: {
        ...(graph.layout.yaxis || {}),
        gridcolor: 'rgba(255,255,255,0.05)',
        linecolor: 'rgba(255,255,255,0.08)',
        tickcolor: 'rgba(255,255,255,0.08)',
        tickprefix: '$',
      },
      title: { text: '' },
      hoverlabel: {
        bgcolor: '#0d1420',
        bordercolor: 'rgba(99,179,237,0.3)',
        font: { family: 'DM Mono, monospace', size: 12, color: '#e8edf5' }
      },
      showlegend: false,
    };

    Plotly.newPlot('chart', graph.data, layout, {
      responsive: true,
      displayModeBar: false
    });
  } catch (e) {
    console.error('Chart error:', e);
  }
}

// ── Copy Report ────────────────────────────────────────────

function copyReport() {
  if (!currentResult) return;
  const r = currentResult.result;
  const meta = parseVerdictMeta(r.moderator || '');

  const report = `
FINDEBATE AI — INVESTMENT REPORT
Stock: ${currentTicker}
Date:  ${new Date().toLocaleDateString('en-US', { year:'numeric', month:'long', day:'numeric' })}
Verdict: ${meta.rec} | Confidence: ${meta.conf} | Risk: ${meta.risk}

════════════════════════════════════
MODERATOR VERDICT
════════════════════════════════════
${r.moderator || ''}

════════════════════════════════════
BULL ANALYSIS
════════════════════════════════════
${r.bull || ''}

════════════════════════════════════
BEAR ANALYSIS
════════════════════════════════════
${r.bear || ''}

════════════════════════════════════
QUANT ANALYSIS
════════════════════════════════════
${r.quant || ''}

════════════════════════════════════
SENTIMENT ANALYSIS
════════════════════════════════════
${r.sentiment || ''}

════════════════════════════════════
RISK ANALYSIS
════════════════════════════════════
${r.risk || ''}

—————
Generated by FinDebate AI · For informational purposes only.
  `.trim();

  navigator.clipboard.writeText(report).then(() => {
    showToast('✓ Report copied to clipboard');
  }).catch(() => {
    showToast('Copy failed — try selecting manually');
  });
}

// ── Reset ──────────────────────────────────────────────────

function resetForm() {
  el('resultsSection').classList.add('hidden');
  el('errorBox').classList.add('hidden');
  el('ticker').value = '';
  el('ticker').focus();
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

// ── Keyboard Shortcut ──────────────────────────────────────

document.addEventListener('keydown', e => {
  if (e.key === 'Enter' && document.activeElement.id === 'ticker') {
    startDebate();
  }
  if (e.key === 'Escape') {
    resetForm();
  }
});

// ── Init ───────────────────────────────────────────────────

document.addEventListener('DOMContentLoaded', () => {
  renderHistory();
  document.getElementById('ticker').focus();
});
