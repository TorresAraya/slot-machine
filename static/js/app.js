(() => {
  const config = JSON.parse(document.getElementById('config').textContent);
  const STORAGE_KEY = 'emoji-slots:v2'; // v2: 3x5 grid, bumped to drop incompatible 3x3 saves

  const el = {
    reels: document.getElementById('reels'),
    balance: document.getElementById('balance-value'),
    jackpot: document.getElementById('jackpot-value'),
    message: document.getElementById('message'),
    lever: document.getElementById('lever'),
    betValue: document.getElementById('bet-value'),
    betMinus: document.getElementById('bet-minus'),
    betPlus: document.getElementById('bet-plus'),
    chips: document.querySelectorAll('.chip'),
    totalBetValue: document.getElementById('total-bet-value'),
    jackpotBanner: document.getElementById('jackpot-banner'),
    resetBtn: document.getElementById('reset-btn'),
    clearHistoryBtn: document.getElementById('clear-history-btn'),
    historyBody: document.getElementById('history-body'),
    statsList: document.getElementById('stats-list'),
    chart: document.getElementById('balance-chart'),
  };

  const ROWS = config.gridRows, COLS = config.gridCols;

  function defaultState() {
    return {
      balance: config.startingBalance,
      jackpot: config.jackpotBase,
      betPerLine: 10,
      history: [],
      stats: { spins: 0, totalWagered: 0, totalWon: 0, biggestWin: 0, jackpotsWon: 0 },
      balanceSeries: [config.startingBalance],
      lastGrid: null,
    };
  }

  function loadState() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) return defaultState();
      const parsed = JSON.parse(raw);
      return { ...defaultState(), ...parsed };
    } catch (e) {
      return defaultState();
    }
  }

  let state = loadState();

  function saveState() {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
  }

  function randomSymbolEmoji() {
    const s = config.symbols[Math.floor(Math.random() * config.symbols.length)];
    return s.emoji;
  }

  // Build the 3x3 grid of cell elements once.
  const cellEls = [];
  for (let r = 0; r < ROWS; r++) {
    const row = [];
    for (let c = 0; c < COLS; c++) {
      const cell = document.createElement('div');
      cell.className = 'cell';
      cell.dataset.row = r;
      cell.dataset.col = c;
      el.reels.appendChild(cell);
      row.push(cell);
    }
    cellEls.push(row);
  }

  function setStaticGrid(flatEmojis) {
    for (let r = 0; r < ROWS; r++) {
      for (let c = 0; c < COLS; c++) {
        cellEls[r][c].textContent = flatEmojis ? flatEmojis[r][c] : randomSymbolEmoji();
        cellEls[r][c].classList.remove('win', 'jackpot-win');
      }
    }
  }

  function fmt(n) {
    return Number(n).toLocaleString('es-ES', { maximumFractionDigits: 2 });
  }

  function renderWallet() {
    el.balance.textContent = `${fmt(state.balance)} ${config.currencySymbol}`;
    el.jackpot.textContent = `${fmt(state.jackpot)} ${config.currencySymbol}`;
  }

  function renderBetControls() {
    el.betValue.textContent = state.betPerLine;
    el.totalBetValue.textContent = fmt(state.betPerLine * config.numLines);
    el.chips.forEach((chip) => {
      chip.classList.toggle('active', Number(chip.dataset.bet) === state.betPerLine);
    });
  }

  function renderStats() {
    const s = state.stats;
    const net = s.totalWon - s.totalWagered;
    el.statsList.innerHTML = `
      <li><span>Tiradas</span><strong>${s.spins}</strong></li>
      <li><span>Total apostado</span><strong>${fmt(s.totalWagered)}</strong></li>
      <li><span>Total ganado</span><strong>${fmt(s.totalWon)}</strong></li>
      <li><span>Balance neto</span><strong>${net >= 0 ? '+' : ''}${fmt(net)}</strong></li>
      <li><span>Mayor premio</span><strong>${fmt(s.biggestWin)}</strong></li>
      <li><span>Jackpots ganados</span><strong>${s.jackpotsWon}</strong></li>
    `;
  }

  function renderHistory() {
    el.historyBody.innerHTML = state.history.map((h) => `
      <tr class="${h.jackpot ? 'jackpot' : h.win > 0 ? 'win' : ''}">
        <td>${h.time}</td>
        <td>${fmt(h.bet)}</td>
        <td>${h.grid}</td>
        <td>${h.win > 0 ? '+' + fmt(h.win) : '-'}</td>
        <td>${fmt(h.balanceAfter)}</td>
      </tr>
    `).join('');
  }

  function drawChart() {
    const ctx = el.chart.getContext('2d');
    const w = el.chart.width, h = el.chart.height;
    ctx.clearRect(0, 0, w, h);
    const series = state.balanceSeries.slice(-40);
    if (series.length < 2) return;
    const min = Math.min(...series), max = Math.max(...series);
    const range = max - min || 1;
    ctx.beginPath();
    series.forEach((val, i) => {
      const x = (i / (series.length - 1)) * (w - 8) + 4;
      const y = h - 4 - ((val - min) / range) * (h - 8);
      if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    });
    ctx.strokeStyle = '#ffcf5c';
    ctx.lineWidth = 2;
    ctx.stroke();
  }

  function renderAll() {
    renderWallet();
    renderBetControls();
    renderStats();
    renderHistory();
    drawChart();
  }

  function showMessage(text, kind) {
    el.message.textContent = text;
    el.message.className = `message ${kind || ''}`.trim();
  }

  function setControlsEnabled(enabled) {
    el.lever.disabled = !enabled;
    el.betMinus.disabled = !enabled;
    el.betPlus.disabled = !enabled;
    el.chips.forEach((c) => { c.disabled = !enabled; });
  }

  function changeBet(delta) {
    const next = Math.min(config.maxBetPerLine, Math.max(1, state.betPerLine + delta));
    state.betPerLine = next;
    saveState();
    renderBetControls();
  }

  el.betMinus.addEventListener('click', () => changeBet(-5));
  el.betPlus.addEventListener('click', () => changeBet(5));
  el.chips.forEach((chip) => {
    chip.addEventListener('click', () => {
      state.betPerLine = Number(chip.dataset.bet);
      saveState();
      renderBetControls();
    });
  });

  el.resetBtn.addEventListener('click', () => {
    if (!window.confirm(`¿Reiniciar tu saldo a ${config.startingBalance} ${config.currencyName}?`)) return;
    state.balance = config.startingBalance;
    state.balanceSeries.push(state.balance);
    saveState();
    renderAll();
    showMessage('Saldo reiniciado.', '');
  });

  el.clearHistoryBtn.addEventListener('click', () => {
    if (!window.confirm('¿Borrar historial y estadísticas? El saldo y el jackpot no se ven afectados.')) return;
    state.history = [];
    state.stats = { spins: 0, totalWagered: 0, totalWon: 0, biggestWin: 0, jackpotsWon: 0 };
    saveState();
    renderAll();
  });

  function sleep(ms) {
    return new Promise((resolve) => setTimeout(resolve, ms));
  }

  async function fetchSpin(betPerLine, jackpotPool) {
    const res = await fetch('/api/spin', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ bet_per_line: betPerLine, jackpot_pool: jackpotPool }),
    });
    if (!res.ok) {
      const body = await res.json().catch(() => ({}));
      throw new Error(body.error || 'Error del servidor');
    }
    return res.json();
  }

  let spinning = false;

  async function doSpin() {
    if (spinning) return;
    const betPerLine = state.betPerLine;
    const totalBet = betPerLine * config.numLines;

    if (totalBet > state.balance) {
      showMessage(`Saldo insuficiente para apostar ${fmt(totalBet)} ${config.currencySymbol}.`, 'error');
      return;
    }

    spinning = true;
    setControlsEnabled(false);
    el.jackpotBanner.classList.add('hidden');
    showMessage('Girando...', '');

    state.balance -= totalBet;
    saveState();
    renderWallet();

    el.lever.classList.add('pulled');
    setTimeout(() => el.lever.classList.remove('pulled'), 300);

    const flickerIntervals = [];
    for (let r = 0; r < ROWS; r++) {
      for (let c = 0; c < COLS; c++) {
        cellEls[r][c].classList.remove('win', 'jackpot-win');
        cellEls[r][c].classList.add('spinning');
        flickerIntervals.push(setInterval(() => {
          cellEls[r][c].textContent = randomSymbolEmoji();
        }, 70));
      }
    }

    let response = null;
    let errorMessage = null;
    try {
      response = await fetchSpin(betPerLine, state.jackpot);
    } catch (e) {
      errorMessage = e.message;
    }

    if (errorMessage) {
      flickerIntervals.forEach(clearInterval);
      for (let r = 0; r < ROWS; r++) for (let c = 0; c < COLS; c++) cellEls[r][c].classList.remove('spinning');
      state.balance += totalBet; // refund, spin never happened
      saveState();
      renderWallet();
      showMessage(`Error: ${errorMessage}`, 'error');
      setControlsEnabled(true);
      spinning = false;
      return;
    }

    // Reveal columns left-to-right with the real result, classic slot feel.
    const stepMs = 220;
    for (let c = 0; c < COLS; c++) {
      await sleep(stepMs);
      for (let r = 0; r < ROWS; r++) {
        clearInterval(flickerIntervals[r * COLS + c]);
        cellEls[r][c].classList.remove('spinning');
        cellEls[r][c].textContent = response.grid[r][c];
      }
    }

    response.line_wins.forEach((win) => {
      win.cells.forEach(([r, c]) => {
        cellEls[r][c].classList.add(win.is_jackpot ? 'jackpot-win' : 'win');
      });
    });

    state.balance += response.total_win;
    state.jackpot = response.jackpot_pool;
    state.balanceSeries.push(state.balance);
    if (state.balanceSeries.length > 200) state.balanceSeries = state.balanceSeries.slice(-200);
    state.lastGrid = response.grid;

    state.stats.spins += 1;
    state.stats.totalWagered += totalBet;
    state.stats.totalWon += response.total_win;
    state.stats.biggestWin = Math.max(state.stats.biggestWin, response.total_win);
    if (response.jackpot_won) state.stats.jackpotsWon += 1;

    state.history.unshift({
      time: new Date().toLocaleTimeString('es-ES'),
      bet: totalBet,
      grid: response.grid.map((row) => row.join(' ')).join(' / '),
      win: response.total_win,
      balanceAfter: state.balance,
      jackpot: response.jackpot_won,
    });
    state.history = state.history.slice(0, 50);

    saveState();
    renderAll();

    if (response.jackpot_won) {
      el.jackpotBanner.classList.remove('hidden');
      showMessage(`¡JACKPOT de ${fmt(response.total_win)} ${config.currencySymbol}!`, 'win');
      setTimeout(() => el.jackpotBanner.classList.add('hidden'), 2600);
    } else if (response.total_win > 0) {
      showMessage(`¡Ganaste ${fmt(response.total_win)} ${config.currencySymbol}!`, 'win');
    } else {
      showMessage('Sin premio esta vez. ¡Sigue intentando!', '');
    }

    setControlsEnabled(true);
    spinning = false;
  }

  el.lever.addEventListener('click', doSpin);
  document.addEventListener('keydown', (e) => {
    if (e.code === 'Space' && !spinning) {
      e.preventDefault();
      doSpin();
    }
  });

  setStaticGrid(state.lastGrid);
  renderAll();
})();
