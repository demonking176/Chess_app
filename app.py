import streamlit as st
from streamlit.components.v1 import html as st_html
from datetime import datetime

st.set_page_config(page_title="Classic Chess", layout="wide", initial_sidebar_state="collapsed")

# ─────────────────────────────────────────────
#  SESSION STATE
# ─────────────────────────────────────────────
if "fen" not in st.session_state:
    st.session_state.fen = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w"
if "moves" not in st.session_state:
    st.session_state.moves = []
if "start_time" not in st.session_state:
    st.session_state.start_time = datetime.now()

# ─────────────────────────────────────────────
#  GLOBAL CSS  (Streamlit shell only)
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;900&family=Source+Code+Pro:wght@400;600&display=swap');

html, body, [data-testid="stAppViewContainer"] {
    background: #0e0e0e !important;
}
[data-testid="stAppViewContainer"] > .main { background: #0e0e0e; }
[data-testid="block-container"] { padding: 1.5rem 2rem; background: #0e0e0e; }

h1 {
    font-family: 'Playfair Display', serif !important;
    font-size: 2.6rem;
    font-weight: 900;
    color: #f5f0e8;
    text-align: center;
    letter-spacing: 0.12em;
    margin: 0 0 1.5rem;
    border-bottom: 1px solid #333;
    padding-bottom: 0.8rem;
}

/* Buttons */
.stButton > button {
    font-family: 'Playfair Display', serif;
    font-weight: 700;
    font-size: 15px;
    color: #f5f0e8;
    background: #1a1a1a;
    border: 1px solid #555;
    border-radius: 4px;
    padding: 10px 22px;
    letter-spacing: 0.06em;
    transition: background 0.2s, border-color 0.2s;
    width: 100%;
}
.stButton > button:hover {
    background: #2a2a2a;
    border-color: #aaa;
    color: #fff;
}

/* Move log text */
[data-testid="stMarkdownContainer"] p {
    color: #d0c9bc;
    font-family: 'Source Code Pro', monospace;
    font-size: 13px;
    margin: 2px 0;
}

/* Timer text */
.timer-display {
    font-family: 'Source Code Pro', monospace;
    font-size: 1.4rem;
    color: #c8bfa8;
    text-align: center;
    letter-spacing: 0.1em;
    padding: 0.5rem 0;
    border: 1px solid #333;
    border-radius: 4px;
    background: #141414;
    margin-bottom: 1rem;
}

/* Status box */
.status-box {
    padding: 0.5rem 1rem;
    border-radius: 4px;
    font-family: 'Playfair Display', serif;
    font-size: 0.95rem;
    font-weight: 700;
    text-align: center;
    letter-spacing: 0.04em;
    margin-bottom: 0.8rem;
}
.status-white { background:#1e1e1e; color:#f5f0e8; border:1px solid #555; }
.status-black { background:#e8e0d0; color:#111;    border:1px solid #999; }
.status-check  { background:#3a1a1a; color:#f88; border:1px solid #a44; }
.status-end    { background:#1a2a1a; color:#8f8; border:1px solid #4a4; }

/* Section label */
.section-label {
    font-family: 'Playfair Display', serif;
    font-size: 1rem;
    font-weight: 700;
    color: #888;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    margin: 1rem 0 0.4rem;
    border-bottom: 1px solid #222;
    padding-bottom: 4px;
}

/* Scrollable move list */
.move-log {
    max-height: 220px;
    overflow-y: auto;
    background: #111;
    border: 1px solid #222;
    border-radius: 4px;
    padding: 8px;
}
.move-row {
    display: flex;
    gap: 8px;
    align-items: center;
    padding: 2px 0;
    font-family: 'Source Code Pro', monospace;
    font-size: 13px;
    color: #bbb;
}
.move-num { color: #555; min-width: 28px; }
.move-san {
    background: #1c1c1c;
    border: 1px solid #2a2a2a;
    border-radius: 3px;
    padding: 1px 6px;
    color: #d0c9bc;
}

/* Hide Streamlit default elements */
#MainMenu, footer, header { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  CHESS BOARD  (pure HTML/JS — zero gap)
# ─────────────────────────────────────────────
BOARD_HTML = r"""
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { background: transparent; font-family: 'Georgia', serif; }

  .board-shell {
    display: inline-block;
    border: 6px solid #3a3a3a;
    box-shadow: 0 12px 40px rgba(0,0,0,0.8), inset 0 0 0 1px #555;
  }
  table { border-collapse: collapse; display: block; }
  td {
    width: 76px; height: 76px;
    text-align: center; vertical-align: middle;
    cursor: pointer; position: relative;
    border: none; padding: 0;
    transition: filter 0.15s;
  }
  td:hover { filter: brightness(1.15); }

  .lt  { background: #f0d9b5; }
  .dk  { background: #b58863; }
  .sel { background: #f6f669 !important; }
  .last-from { background: rgba(155,199,0,0.41) !important; }
  .last-to   { background: rgba(155,199,0,0.41) !important; }

  /* Legal move dot */
  .hint::after {
    content: '';
    position: absolute;
    top: 50%; left: 50%;
    transform: translate(-50%,-50%);
    width: 26px; height: 26px;
    border-radius: 50%;
    background: rgba(0,0,0,0.18);
    pointer-events: none;
  }
  /* Capture ring */
  .hint-cap::after {
    content: '';
    position: absolute;
    inset: 0;
    border-radius: 0;
    box-shadow: inset 0 0 0 5px rgba(0,0,0,0.18);
    pointer-events: none;
  }

  .piece {
    font-size: 46px;
    line-height: 76px;
    display: block;
    width: 100%; height: 100%;
    user-select: none;
    pointer-events: none;
  }
  .white-p { color: #fff; text-shadow: 0 0 3px #000, 0 0 8px #000; }
  .black-p { color: #1a1a1a; text-shadow: 0 0 3px rgba(255,255,255,0.35); }

  /* Rank/File labels */
  .lbl-rank {
    position: absolute; top: 2px; left: 3px;
    font-size: 10px; font-weight: 600;
    pointer-events: none; line-height: 1;
  }
  .lbl-file {
    position: absolute; bottom: 2px; right: 3px;
    font-size: 10px; font-weight: 600;
    pointer-events: none; line-height: 1;
  }
  .on-lt { color: #b58863; }
  .on-dk { color: #f0d9b5; }

  /* Promotion modal */
  #promo-modal {
    display: none; position: fixed;
    inset: 0; background: rgba(0,0,0,0.7);
    z-index: 999;
    justify-content: center; align-items: center;
  }
  #promo-modal.show { display: flex; }
  .promo-box {
    background: #1a1a1a; border: 2px solid #666;
    border-radius: 6px; padding: 16px;
    display: flex; gap: 12px;
  }
  .promo-btn {
    width: 60px; height: 60px; font-size: 38px;
    background: #222; border: 1px solid #555;
    border-radius: 4px; cursor: pointer;
    display: flex; align-items: center; justify-content: center;
    transition: background 0.15s;
  }
  .promo-btn:hover { background: #333; }
</style>

<div class="board-shell">
  <table id="board"></table>
</div>

<div id="promo-modal">
  <div class="promo-box" id="promo-choices"></div>
</div>

<script>
const GLYPHS = {
  wK:'♔',wQ:'♕',wR:'♖',wB:'♗',wN:'♘',wP:'♙',
  bK:'♚',bQ:'♛',bR:'♜',bB:'♝',bN:'♞',bP:'♟'
};
const FILES = 'abcdefgh';

// ── State ──────────────────────────────────────────────────────
let board = Array.from({length:8}, () => Array(8).fill(null));
let turn = 'w';
let selected = null;
let legalMoves = [];     // [{r,c}]
let lastMove = null;     // {fr,fc,tr,tc}
let castleRights = {wK:true,wQ:true,bK:true,bQ:true};
let enPassant = null;    // {r,c} target square
let promoCallback = null;
let moveLog = [];        // ["e2e4","e7e5",...]

// ── FEN parser ─────────────────────────────────────────────────
function loadFEN(fen) {
  const [pos, t] = fen.split(' ');
  turn = t || 'w';
  const rows = pos.split('/');
  for (let r = 0; r < 8; r++) {
    let c = 0;
    for (const ch of rows[r]) {
      if ('12345678'.includes(ch)) { for(let i=0;i<+ch;i++) board[r][c++]=null; }
      else {
        const col = ch === ch.toUpperCase() ? 'w' : 'b';
        board[r][c++] = col + ch.toUpperCase();
      }
    }
  }
}

// ── Legal move generator ────────────────────────────────────────
function col(p) { return p ? p[0] : null; }
function typ(p) { return p ? p[1] : null; }
function opp(c) { return c==='w'?'b':'w'; }

function rawMoves(r, c, brd, cr, ep) {
  const p = brd[r][c];
  if (!p) return [];
  const color = col(p), type = typ(p), enemy = opp(color);
  const moves = [];

  const addIf = (nr, nc) => {
    if (nr<0||nr>7||nc<0||nc>7) return;
    if (!brd[nr][nc] || col(brd[nr][nc])===enemy) moves.push({r:nr,c:nc});
  };
  const slide = (dr, dc) => {
    let nr=r+dr, nc=c+dc;
    while(nr>=0&&nr<8&&nc>=0&&nc<8) {
      if (!brd[nr][nc]) { moves.push({r:nr,c:nc}); nr+=dr; nc+=dc; }
      else { if(col(brd[nr][nc])===enemy) moves.push({r:nr,c:nc}); break; }
    }
  };

  if (type==='P') {
    const d = color==='w'?-1:1, start = color==='w'?6:1;
    if (r+d>=0&&r+d<8&&!brd[r+d][c]) {
      moves.push({r:r+d,c,quiet:true});
      if (r===start&&!brd[r+2*d][c]) moves.push({r:r+2*d,c,quiet:true});
    }
    for (const dc of [-1,1]) {
      if (c+dc<0||c+dc>7) continue;
      if (brd[r+d]&&brd[r+d][c+dc]&&col(brd[r+d][c+dc])===enemy) moves.push({r:r+d,c:c+dc});
      if (ep&&ep.r===r+d&&ep.c===c+dc) moves.push({r:r+d,c:c+dc,ep:true});
    }
  } else if (type==='N') {
    for (const [dr,dc] of [[-2,-1],[-2,1],[-1,-2],[-1,2],[1,-2],[1,2],[2,-1],[2,1]]) addIf(r+dr,c+dc);
  } else if (type==='B') {
    for (const [dr,dc] of [[-1,-1],[-1,1],[1,-1],[1,1]]) slide(dr,dc);
  } else if (type==='R') {
    for (const [dr,dc] of [[-1,0],[1,0],[0,-1],[0,1]]) slide(dr,dc);
  } else if (type==='Q') {
    for (const [dr,dc] of [[-1,-1],[-1,1],[1,-1],[1,1],[-1,0],[1,0],[0,-1],[0,1]]) slide(dr,dc);
  } else if (type==='K') {
    for (const [dr,dc] of [[-1,-1],[-1,0],[-1,1],[0,-1],[0,1],[1,-1],[1,0],[1,1]]) addIf(r+dr,c+dc);
    // Castling
    const rank = color==='w'?7:0;
    if (r===rank&&c===4) {
      if (cr[color+'K']&&!brd[rank][5]&&!brd[rank][6]) moves.push({r:rank,c:6,castle:'K'});
      if (cr[color+'Q']&&!brd[rank][3]&&!brd[rank][2]&&!brd[rank][1]) moves.push({r:rank,c:2,castle:'Q'});
    }
  }
  return moves;
}

function kingPos(color, brd) {
  for (let r=0;r<8;r++) for (let c=0;c<8;c++) if(brd[r][c]===color+'K') return {r,c};
  return null;
}

function isAttacked(r, c, byColor, brd) {
  for (let rr=0;rr<8;rr++) for (let cc=0;cc<8;cc++) {
    if (col(brd[rr][cc])===byColor) {
      const ms = rawMoves(rr,cc,brd,{wK:false,wQ:false,bK:false,bQ:false},null);
      if (ms.some(m=>m.r===r&&m.c===c)) return true;
    }
  }
  return false;
}

function legalFor(r, c) {
  const p = board[r][c];
  if (!p||col(p)!==turn) return [];
  const raws = rawMoves(r,c,board,castleRights,enPassant);
  return raws.filter(m => {
    const nb = board.map(row=>[...row]);
    nb[m.r][m.c] = p;
    nb[r][c] = null;
    if (m.ep) nb[r][m.c] = null;
    if (m.castle) {
      const rank = r;
      if (m.castle==='K') { nb[rank][5]=nb[rank][7]; nb[rank][7]=null; }
      else { nb[rank][3]=nb[rank][0]; nb[rank][0]=null; }
    }
    const kp = kingPos(col(p), nb);
    if (!kp) return false;
    // castling: king must not pass through check
    if (m.castle) {
      const mid = m.castle==='K'?5:3;
      if (isAttacked(r,4,opp(col(p)),board)||isAttacked(r,mid,opp(col(p)),board)) return false;
    }
    return !isAttacked(kp.r, kp.c, opp(col(p)), nb);
  });
}

function inCheck() {
  const kp = kingPos(turn, board);
  return kp && isAttacked(kp.r, kp.c, opp(turn), board);
}

function hasAnyLegal() {
  for (let r=0;r<8;r++) for (let c=0;c<8;c++)
    if (col(board[r][c])===turn && legalFor(r,c).length>0) return true;
  return false;
}

// ── Apply move ──────────────────────────────────────────────────
function applyMove(fr, fc, tr, tc, promoType) {
  const p = board[fr][fc];
  const color = col(p), type = typ(p);
  const move = legalMoves.find(m=>m.r===tr&&m.c===tc);

  enPassant = null;

  if (move.ep) board[fr][tc] = null;
  if (move.castle) {
    const rank = fr;
    if (move.castle==='K') { board[rank][5]=board[rank][7]; board[rank][7]=null; }
    else { board[rank][3]=board[rank][0]; board[rank][0]=null; }
  }
  board[tr][tc] = p;
  board[fr][fc] = null;

  // En passant target
  if (type==='P'&&Math.abs(tr-fr)===2) enPassant={r:(fr+tr)>>1, c:fc};

  // Promotion
  if (type==='P'&&(tr===0||tr===7)) {
    board[tr][tc] = color+(promoType||'Q');
  }

  // Update castle rights
  if (type==='K') { castleRights[color+'K']=false; castleRights[color+'Q']=false; }
  if (type==='R') {
    if (fc===7) castleRights[color+'K']=false;
    if (fc===0) castleRights[color+'Q']=false;
  }

  lastMove = {fr,fc,tr,tc};
  const san = FILES[fc]+''+(8-fr)+FILES[tc]+''+(8-tr);
  moveLog.push(san);

  turn = opp(turn);
  selected = null; legalMoves = [];
  renderBoard();
  postMoveState();
}

function postMoveState() {
  const check = inCheck();
  const hasMove = hasAnyLegal();
  let status = '';
  if (!hasMove) status = check ? (opp(turn)+' wins by checkmate') : 'draw by stalemate';
  else if (check) status = 'check';
  // send state up to Streamlit via URL param trick
  sendState(status);
}

// ── Render ──────────────────────────────────────────────────────
function renderBoard() {
  const tbody = document.getElementById('board');
  tbody.innerHTML = '';

  const lSet = new Set(legalMoves.map(m=>m.r+','+m.c));
  const capSet = new Set(legalMoves.filter(m=>board[m.r][m.c]||m.ep).map(m=>m.r+','+m.c));

  for (let r=0;r<8;r++) {
    const tr = document.createElement('tr');
    for (let c=0;c<8;c++) {
      const td = document.createElement('td');
      const isLight = (r+c)%2===0;
      td.className = isLight?'lt':'dk';
      const key = r+','+c;

      if (selected&&selected[0]===r&&selected[1]===c) td.classList.add('sel');
      else if (lastMove&&((lastMove.fr===r&&lastMove.fc===c)||(lastMove.tr===r&&lastMove.tc===c)))
        td.classList.add(lastMove.fr===r&&lastMove.fc===c?'last-from':'last-to');

      if (lSet.has(key)) td.classList.add(capSet.has(key)?'hint-cap':'hint');

      // Coordinate labels
      const lblCls = isLight?'on-lt':'on-dk';
      if (c===0) {
        const rl=document.createElement('span');
        rl.className='lbl-rank '+lblCls;
        rl.textContent=8-r;
        td.appendChild(rl);
      }
      if (r===7) {
        const fl=document.createElement('span');
        fl.className='lbl-file '+lblCls;
        fl.textContent=FILES[c];
        td.appendChild(fl);
      }

      const p = board[r][c];
      if (p) {
        const sp = document.createElement('span');
        sp.className='piece '+(col(p)==='w'?'white-p':'black-p');
        sp.textContent = GLYPHS[p] || '?';
        td.appendChild(sp);
      }

      td.onclick = (()=>{const rr=r,cc=c;return()=>clickSq(rr,cc);})();
      tr.appendChild(td);
    }
    tbody.appendChild(tr);
  }
}

// ── Click handler ───────────────────────────────────────────────
function clickSq(r, c) {
  if (selected) {
    const move = legalMoves.find(m=>m.r===r&&m.c===c);
    if (move) {
      const p = board[selected[0]][selected[1]];
      const isPromo = typ(p)==='P'&&(r===0||r===7);
      if (isPromo) {
        showPromo(col(p), () => {
          const pt = promoCallback;
          applyMove(selected[0],selected[1],r,c,pt);
        });
        return;
      }
      applyMove(selected[0],selected[1],r,c);
      return;
    }
    if (col(board[r][c])===turn) {
      selected=[r,c]; legalMoves=legalFor(r,c); renderBoard(); return;
    }
    selected=null; legalMoves=[]; renderBoard(); return;
  }
  if (col(board[r][c])===turn) {
    selected=[r,c]; legalMoves=legalFor(r,c); renderBoard();
  }
}

// ── Promotion UI ────────────────────────────────────────────────
function showPromo(color, cb) {
  const modal=document.getElementById('promo-modal');
  const box=document.getElementById('promo-choices');
  box.innerHTML='';
  modal.className='show';
  for (const t of ['Q','R','B','N']) {
    const btn=document.createElement('button');
    btn.className='promo-btn';
    btn.textContent=GLYPHS[color+t];
    btn.style.color=color==='w'?'#fff':'#1a1a1a';
    btn.style.textShadow=color==='w'?'0 0 4px #000':'0 0 4px rgba(255,255,255,0.3)';
    btn.onclick=()=>{ modal.className=''; promoCallback=t; cb(); };
    box.appendChild(btn);
  }
}

// ── State bridge (Streamlit) ────────────────────────────────────
function sendState(status) {
  // Encode moveLog as JSON in query string – Streamlit reads via st.query_params
  const data = {moves: moveLog, status, turn};
  window.parent.postMessage({type:'chess_state', data}, '*');
}

// Init
loadFEN("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w");
renderBoard();
</script>
"""

# ─────────────────────────────────────────────
#  LAYOUT
# ─────────────────────────────────────────────
st.title("♔  CLASSIC  CHESS  ♛")

left_col, right_col = st.columns([3, 1.3], gap="large")

with left_col:
    # The board — full HTML block, zero Streamlit elements inside it
    st_html(BOARD_HTML, height=630, scrolling=False)

with right_col:
    # Timer
    elapsed = datetime.now() - st.session_state.start_time
    st.markdown(
        f'<div class="timer-display">⏱  {str(elapsed).split(".")[0]}</div>',
        unsafe_allow_html=True
    )

    # Turn indicator
    st.markdown('<div class="section-label">Turn</div>', unsafe_allow_html=True)
    turn_label = "White to move" if len(st.session_state.moves) % 2 == 0 else "Black to move"
    turn_cls = "status-white" if len(st.session_state.moves) % 2 == 0 else "status-black"
    st.markdown(f'<div class="status-box {turn_cls}">{turn_label}</div>', unsafe_allow_html=True)

    # Controls
    st.markdown('<div class="section-label">Controls</div>', unsafe_allow_html=True)
    if st.button("⟳  New Game", key="new_game"):
        st.session_state.moves = []
        st.session_state.start_time = datetime.now()
        st.rerun()

    # Move log
    if st.session_state.moves:
        st.markdown('<div class="section-label">Moves</div>', unsafe_allow_html=True)
        rows_html = ""
        for i in range(0, len(st.session_state.moves), 2):
            num = i // 2 + 1
            w = st.session_state.moves[i]
            b = st.session_state.moves[i+1] if i+1 < len(st.session_state.moves) else ""
            rows_html += f'''
            <div class="move-row">
              <span class="move-num">{num}.</span>
              <span class="move-san">{w}</span>
              {"<span class='move-san'>"+b+"</span>" if b else ""}
            </div>'''
            
        st.markdown(f'<div class="move-log">{rows_html}</div>', unsafe_allow_html=True)

    st.markdown("""
    <div style="margin-top:2rem; font-size:11px; color:#444; font-family:'Source Code Pro',monospace; line-height:1.8;">
    Click piece → click destination<br>
    Green dots = legal moves<br>
    Yellow = last move<br>
    Pawn reaches end → promotion menu
    </div>
    """, unsafe_allow_html=True)  