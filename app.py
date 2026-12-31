import hashlib
import http.server
import json
import os
import re
import sqlite3
import urllib.parse
import webbrowser

HOST = os.environ.get("HOST", "127.0.0.1")
PORT = int(os.environ.get("PORT", "3000"))
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "wish.db")
MUSIC_DIR = os.path.join(BASE_DIR, "music")
EDIT_KEY = os.environ.get("WISH_EDIT_KEY", "kishan2027")

DEFAULT_DATA = {
    "title": "Happy New Year 2027",
    "names": "Kishan & You",
    "message": (
        "Thank you for being the best part of my 2026. As we step out of the "
        "2026 gate and walk into 2027 together, here is to more laughter, more "
        "memories, and every dream coming true."
    ),
    "theme": "gold",
    "song_url": "",
    "photos": [],
}


def init_db():
    os.makedirs(MUSIC_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS wish_data (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            payload TEXT NOT NULL,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    cur.execute("SELECT payload FROM wish_data WHERE id = 1")
    if cur.fetchone() is None:
        cur.execute(
            "INSERT INTO wish_data (id, payload) VALUES (1, ?)",
            (json.dumps(DEFAULT_DATA, ensure_ascii=False),),
        )
        conn.commit()
    conn.close()


def read_wish_data():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT payload FROM wish_data WHERE id = 1")
    row = cur.fetchone()
    conn.close()
    if not row:
        return dict(DEFAULT_DATA)
    merged = dict(DEFAULT_DATA)
    merged.update(json.loads(row[0]))
    if not isinstance(merged.get("photos"), list):
        merged["photos"] = []
    return merged


def write_wish_data(data):
    clean = {
        "title": str(data.get("title") or DEFAULT_DATA["title"]).strip(),
        "names": str(data.get("names") or DEFAULT_DATA["names"]).strip(),
        "message": str(data.get("message") or ""),
        "theme": data.get("theme") if data.get("theme") in ("gold", "rose", "blue") else "gold",
        "song_url": str(data.get("song_url") or "").strip(),
        "photos": [
            {
                "src": str(p.get("src") or ""),
                "caption": str(p.get("caption") or "").strip(),
            }
            for p in (data.get("photos") or [])
            if isinstance(p, dict) and str(p.get("src") or "").startswith("data:image/")
        ],
    }
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO wish_data (id, payload, updated_at)
        VALUES (1, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(id) DO UPDATE SET
            payload = excluded.payload,
            updated_at = CURRENT_TIMESTAMP
        """,
        (json.dumps(clean, ensure_ascii=False),),
    )
    conn.commit()
    conn.close()
    return clean


SHARED_STYLES = """
  :root {
    --bg1: #0b0d1f; --bg2: #1c1638; --accent: #f6c453; --accent2: #ff7aa2;
    --text: #f8f5ff; --card: rgba(255, 255, 255, 0.08);
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    font-family: 'Segoe UI', system-ui, sans-serif;
    background: linear-gradient(180deg, var(--bg1) 0%, var(--bg2) 60%, #090a16 100%);
    color: var(--text); min-height: 100vh; overflow-x: hidden;
  }
  #stars { position: fixed; inset: 0; pointer-events: none; z-index: 0; }
  .btn {
    background: rgba(255,255,255,0.12); border: 1px solid rgba(255,255,255,0.22);
    color: var(--text); padding: 8px 14px; border-radius: 999px; cursor: pointer; font-size: 13px;
  }
  .btn:hover { background: var(--accent); color: #111; }
  .btn-primary { background: var(--accent); color: #111; font-weight: 600; border: none; padding: 11px 20px; }
  .btn-danger { background: #d9385a; color: #fff; border: none; padding: 6px 11px; border-radius: 999px; font-size: 12px; cursor: pointer; }
  main { position: relative; z-index: 2; max-width: 980px; margin: 0 auto; padding: 72px 20px 80px; text-align: center; }
  .subtitle { letter-spacing: 2px; text-transform: uppercase; font-size: 12px; color: var(--accent); margin-bottom: 10px; }
  h1 { font-size: clamp(2rem, 5vw, 3.4rem); margin-bottom: 12px; background: linear-gradient(90deg, #fff, var(--accent), var(--accent2)); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
  .names { font-size: 1.15rem; opacity: 0.9; margin-bottom: 28px; }
  .stage { position: relative; height: 310px; margin: 20px auto 30px; border-radius: 24px; background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.12); overflow: hidden; }
  .path { position: absolute; bottom: 0; left: 0; right: 0; height: 54px; background: #141126; border-top: 2px solid rgba(246,196,83,0.4); }
  .gate { position: absolute; bottom: 52px; width: 112px; height: 150px; border: 5px solid var(--accent); border-bottom: none; border-radius: 60px 60px 0 0; display: flex; flex-direction: column; align-items: center; padding-top: 18px; }
  .gate-2026 { left: 7%; }
  .gate-2027 { right: 7%; border-color: var(--accent2); }
  .gate-year { font-weight: 800; font-size: 22px; color: #fff; }
  .gate-label { font-size: 10px; text-transform: uppercase; margin-top: 4px; }
  .couple { position: absolute; bottom: 50px; left: 11%; width: 78px; height: 92px; transition: left 4.2s ease-in-out; z-index: 4; }
  .couple.walking { animation: bob 0.55s ease-in-out infinite; }
  @keyframes bob { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(-6px); } }
  .heart-float { position: absolute; top: -12px; left: 32px; font-size: 18px; }
  .wish-card { background: var(--card); border: 1px solid rgba(255,255,255,0.14); border-radius: 20px; padding: 28px; margin: 28px auto; max-width: 720px; line-height: 1.75; white-space: pre-wrap; }
  .gallery-title { margin: 44px 0 20px; font-size: 1.4rem; color: var(--accent); }
  .gallery { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 22px; align-items: start; }
  .id-card { background: #f7f4ee; color: #181822; border-radius: 16px; overflow: hidden; box-shadow: 0 16px 34px rgba(0,0,0,0.45); text-align: left; }
  .id-header { background: #17182b; color: #fff; padding: 9px 12px; display: flex; justify-content: space-between; align-items: center; font-size: 11px; }
  .id-badge { color: var(--accent); font-weight: 700; }
  .id-photo-frame { background: #10111d; padding: 10px 12px 0; display: flex; justify-content: center; }
  .id-photo-frame img { width: 100%; height: auto; max-height: 360px; object-fit: contain; border-radius: 8px; }
  .id-lanyard-hole { width: 34px; height: 6px; border-radius: 999px; background: rgba(24,24,34,0.22); margin: 8px auto 0; }
  .id-body { padding: 12px 14px 14px; border-top: 1px dashed rgba(24,24,34,0.18); }
  .id-caption { font-size: 15px; font-weight: 700; color: #151520; margin-bottom: 6px; word-break: break-word; }
  .id-meta { display: flex; justify-content: space-between; font-size: 11px; color: #55586b; text-transform: uppercase; }
"""

STAR_SCRIPT = """
  const canvas = document.getElementById('stars'), ctx = canvas.getContext('2d');
  let stars = [];
  function resize() {
    canvas.width = window.innerWidth; canvas.height = window.innerHeight;
    stars = Array.from({ length: 90 }, () => ({ x: Math.random() * canvas.width, y: Math.random() * canvas.height, r: Math.random() * 1.6 + 0.4, a: Math.random() }));
  }
  function drawStars() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    stars.forEach(s => {
      s.a = Math.max(0.2, Math.min(1, s.a + (Math.random() - 0.5) * 0.05));
      ctx.fillStyle = `rgba(255,255,255,${s.a})`;
      ctx.beginPath(); ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2); ctx.fill();
    });
    requestAnimationFrame(drawStars);
  }
  window.addEventListener('resize', resize); resize(); drawStars();
  const themes = {
    gold: { bg1: '#0b0d1f', bg2: '#1c1638', accent: '#f6c453', accent2: '#ff7aa2' },
    rose: { bg1: '#1a0b16', bg2: '#33122a', accent: '#ff8fab', accent2: '#ffd166' },
    blue: { bg1: '#061224', bg2: '#0f2947', accent: '#7bdff2', accent2: '#f7d154' }
  };
  function applyTheme(name) {
    const t = themes[name] || themes.gold;
    for (const k in t) document.documentElement.style.setProperty('--' + k, t[k]);
  }
  function esc(s) { return String(s || '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
"""

VIEWER_HTML = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" /><meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>From 2026 to 2027</title>
<style>{SHARED_STYLES} .topbar {{ position: fixed; top: 14px; right: 14px; z-index: 50; }}</style>
</head>
<body>
<canvas id="stars"></canvas>
<div class="topbar"><button class="btn" id="musicBtn" onclick="toggleMusic()" style="display:none;">Play Song</button></div>
<audio id="bgMusic" loop></audio>
<main>
  <div class="subtitle">From 2026 to 2027</div>
  <h1 id="displayTitle">Happy New Year 2027</h1>
  <div class="names" id="displayNames"></div>
  <div class="stage">
    <div class="gate gate-2026"><div class="gate-year">2026</div><div class="gate-label">Start</div></div>
    <div class="couple" id="couple">
      <div class="heart-float">❤️</div>
      <svg viewBox="0 0 100 110" width="78" height="92" xmlns="http://www.w3.org/2000/svg">
        <circle cx="30" cy="22" r="10" fill="#ffd9c0"/><path d="M20 20 Q30 6 40 20" fill="#222"/>
        <rect x="20" y="34" width="20" height="36" rx="8" fill="#5da9e9"/>
        <rect x="22" y="70" width="6" height="28" rx="3" fill="#2c3e50"/><rect x="32" y="70" width="6" height="28" rx="3" fill="#2c3e50"/>
        <line x1="40" y1="48" x2="60" y2="48" stroke="#ffd9c0" stroke-width="5" stroke-linecap="round"/>
        <circle cx="70" cy="24" r="9.5" fill="#ffd9c0"/><path d="M59 26 Q70 5 81 26 L82 40 L58 40 Z" fill="#2c1b18"/>
        <path d="M59 35 L81 35 L86 76 L54 76 Z" fill="#ff7aa2"/>
        <rect x="62" y="76" width="5" height="22" rx="2.5" fill="#ffd9c0"/><rect x="73" y="76" width="5" height="22" rx="2.5" fill="#ffd9c0"/>
      </svg>
    </div>
    <div class="gate gate-2027"><div class="gate-year">2027</div><div class="gate-label">New Chapter</div></div>
    <div class="path"></div>
  </div>
  <button class="btn btn-primary" id="walkBtn" onclick="startJourney()">Walk from 2026 to 2027</button>
  <div class="wish-card" id="displayMessage"></div>
  <div class="gallery-title">Our Memories</div>
  <div class="gallery" id="gallery"></div>
</main>
<script>
{STAR_SCRIPT}
  let at2027 = false;
  function startJourney() {{
    const c = document.getElementById('couple'), b = document.getElementById('walkBtn');
    c.classList.add('walking');
    c.style.left = at2027 ? '11%' : 'calc(85% - 40px)';
    b.textContent = at2027 ? 'Walk from 2026 to 2027' : 'Back to 2026 Gate';
    at2027 = !at2027;
    setTimeout(() => c.classList.remove('walking'), 4200);
  }}
  function toggleMusic() {{
    const a = document.getElementById('bgMusic'), b = document.getElementById('musicBtn');
    if (a.paused) {{ a.play().catch(()=>{{}}); b.textContent = 'Pause Song'; }} else {{ a.pause(); b.textContent = 'Play Song'; }}
  }}
  fetch('/api/wish').then(r => r.json()).then(d => {{
    document.getElementById('displayTitle').textContent = d.title || 'Happy New Year 2027';
    document.getElementById('displayNames').textContent = d.names || '';
    document.getElementById('displayMessage').textContent = d.message || '';
    applyTheme(d.theme);
    if (d.song_url) {{ document.getElementById('bgMusic').src = d.song_url; document.getElementById('musicBtn').style.display = 'inline-block'; }}
    const g = document.getElementById('gallery');
    (d.photos || []).forEach((p, i) => {{
      const card = document.createElement('div');
      card.className = 'id-card';
      card.innerHTML = `<div class="id-header"><span class="id-badge">MEMORY PASS</span><span>MEM-${{String(i+1).padStart(2,'0')}}</span></div><div class="id-photo-frame"><img src="${{esc(p.src)}}" /></div><div class="id-lanyard-hole"></div><div class="id-body"><div class="id-caption">${{esc(p.caption || 'Memory #'+(i+1))}}</div><div class="id-meta"><span>${{esc(d.names)}}</span><span>2026 to 2027</span></div></div>`;
      g.appendChild(card);
    }});
  }});
</script>
</body>
</html>
"""

EDITOR_HTML = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" /><meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Edit 2027 Wish</title>
<style>
{SHARED_STYLES}
  .panel {{ background: rgba(20, 20, 40, 0.92); border: 1px solid rgba(255,255,255,0.16); border-radius: 20px; padding: 24px; max-width: 760px; margin: 0 auto 32px; text-align: left; }}
  .field {{ margin-bottom: 14px; }}
  .field label {{ display: block; font-size: 12px; opacity: 0.85; margin-bottom: 5px; }}
  .field input[type="text"], .field textarea, .field select {{ width: 100%; padding: 9px 11px; border-radius: 8px; border: 1px solid rgba(255,255,255,0.2); background: rgba(255,255,255,0.06); color: #fff; }}
  .field textarea {{ min-height: 95px; }}
  .draft-row {{ display: flex; gap: 8px; align-items: center; background: rgba(255,255,255,0.05); padding: 8px; border-radius: 10px; margin-bottom: 8px; }}
  .draft-row img {{ width: 52px; height: 52px; object-fit: cover; border-radius: 6px; }}
  .draft-row input {{ flex: 1; padding: 7px 9px; border-radius: 6px; border: 1px solid rgba(255,255,255,0.2); background: rgba(0,0,0,0.25); color: #fff; }}
  .row-inline {{ display: flex; gap: 8px; align-items: center; }}
  .msg {{ margin-top: 12px; font-size: 13px; color: var(--accent); }}
</style>
</head>
<body>
<canvas id="stars"></canvas>
<main>
  <div class="subtitle">Private Editor</div>
  <h1>Edit 2027 Wish</h1>
  <div class="panel">
    <div class="field"><label>Title</label><input type="text" id="title" /></div>
    <div class="field"><label>Names</label><input type="text" id="names" oninput="syncPreviewNames()" /></div>
    <div class="field"><label>Wish Message</label><textarea id="message"></textarea></div>
    <div class="field"><label>Theme</label><select id="theme" onchange="applyTheme(this.value)"><option value="gold">Midnight Gold</option><option value="rose">Romantic Rose</option><option value="blue">Starry Blue</option></select></div>
    <div class="field">
      <label>Music (Upload MP3/WAV/OGG ya Direct URL)</label>
      <div class="row-inline" style="margin-bottom:8px;">
        <input type="file" id="musicFile" accept="audio/*" />
        <button class="btn" type="button" onclick="uploadMusic()">Upload Song</button>
      </div>
      <input type="text" id="song_url" placeholder="https://example.com/song.mp3 ya /music/track.mp3" />
    </div>
    <div class="field"><label>Add Photos</label><input type="file" id="photoInput" accept="image/*" multiple onchange="addPhotos(event)" /></div>
    <div class="field"><label>Photos &amp; Captions</label><div id="drafts"></div></div>
    <button class="btn btn-primary" onclick="saveDb()">Save to SQLite DB</button>
    <div class="msg" id="status"></div>
  </div>
  <div class="gallery-title">Live Preview</div>
  <div class="gallery" id="preview"></div>
</main>
<script>
{STAR_SCRIPT}
  const key = new URLSearchParams(location.search).get('key') || '';
  let state = {{ title: '', names: '', message: '', theme: 'gold', song_url: '', photos: [] }};
  function compress(file) {{
    return new Promise(res => {{
      const r = new FileReader();
      r.onload = e => {{
        const img = new Image();
        img.onload = () => {{
          const s = Math.min(1, 800 / img.width);
          const c = document.createElement('canvas');
          c.width = Math.round(img.width * s); c.height = Math.round(img.height * s);
          c.getContext('2d').drawImage(img, 0, 0, c.width, c.height);
          res(c.toDataURL('image/jpeg', 0.72));
        }};
        img.src = e.target.result;
      }};
      r.readAsDataURL(file);
    }});
  }}
  async function addPhotos(ev) {{
    for (const f of Array.from(ev.target.files || [])) state.photos.push({{ src: await compress(f), caption: '' }});
    ev.target.value = ''; renderAllLists();
  }}
  function removePhoto(i) {{ state.photos.splice(i, 1); renderAllLists(); }}
  function onCaptionInput(i, val) {{
    state.photos[i].caption = val;
    const el = document.querySelector(`[data-preview-caption="${{i}}"]`);
    if (el) el.textContent = val || ('Memory #' + (i + 1));
  }}
  function syncPreviewNames() {{
    const names = document.getElementById('names').value || '';
    document.querySelectorAll('[data-preview-names]').forEach(el => {{ el.textContent = names; }});
  }}
  function renderPreview() {{
    const pGrid = document.getElementById('preview');
    const names = document.getElementById('names').value || '';
    pGrid.innerHTML = '';
    state.photos.forEach((p, i) => {{
      const card = document.createElement('div'); card.className = 'id-card';
      card.innerHTML = `<div class="id-header"><span class="id-badge">MEMORY PASS</span><span>MEM-${{String(i+1).padStart(2,'0')}}</span></div><div class="id-photo-frame"><img src="${{esc(p.src)}}" /></div><div class="id-lanyard-hole"></div><div class="id-body"><div class="id-caption" data-preview-caption="${{i}}">${{esc(p.caption || 'Memory #'+(i+1))}}</div><div class="id-meta"><span data-preview-names>${{esc(names)}}</span><span>2026 to 2027</span></div></div>`;
      pGrid.appendChild(card);
    }});
  }}
  function renderDrafts() {{
    const d = document.getElementById('drafts');
    d.innerHTML = '';
    state.photos.forEach((p, i) => {{
      const row = document.createElement('div'); row.className = 'draft-row';
      const img = document.createElement('img'); img.src = p.src;
      const inp = document.createElement('input');
      inp.type = 'text'; inp.value = p.caption || ''; inp.placeholder = 'Text under photo...';
      inp.addEventListener('input', () => onCaptionInput(i, inp.value));
      const del = document.createElement('button');
      del.type = 'button'; del.className = 'btn-danger'; del.textContent = 'Delete';
      del.addEventListener('click', () => removePhoto(i));
      row.append(img, inp, del); d.appendChild(row);
    }});
  }}
  function renderAllLists() {{ renderDrafts(); renderPreview(); }}
  async function uploadMusic() {{
    const f = document.getElementById('musicFile').files[0];
    if (!f) {{ document.getElementById('status').textContent = 'Pehle audio file chuno.'; return; }}
    const buf = await f.arrayBuffer();
    const res = await fetch(`/api/music?key=${{encodeURIComponent(key)}}&name=${{encodeURIComponent(f.name)}}`, {{
      method: 'POST', headers: {{ 'Content-Type': f.type || 'application/octet-stream' }}, body: buf
    }});
    const out = await res.json();
    if (res.ok && out.song_url) {{
      document.getElementById('song_url').value = out.song_url;
      state.song_url = out.song_url;
      document.getElementById('status').textContent = 'Song uploaded. Save to SQLite DB dabao.';
    }} else {{
      document.getElementById('status').textContent = out.error || 'Upload failed.';
    }}
  }}
  async function saveDb() {{
    const payload = {{
      title: document.getElementById('title').value, names: document.getElementById('names').value,
      message: document.getElementById('message').value, theme: document.getElementById('theme').value,
      song_url: document.getElementById('song_url').value, photos: state.photos
    }};
    applyTheme(payload.theme);
    const res = await fetch(`/api/wish?key=${{encodeURIComponent(key)}}`, {{ method: 'POST', headers: {{ 'Content-Type': 'application/json' }}, body: JSON.stringify(payload) }});
    const out = await res.json();
    document.getElementById('status').textContent = res.ok ? 'Saved to wish.db.' : (out.error || 'Error');
    renderPreview();
  }}
  fetch('/api/wish').then(r => r.json()).then(d => {{
    state = d;
    for (const k of ['title', 'names', 'message', 'theme', 'song_url']) document.getElementById(k).value = d[k] || '';
    applyTheme(d.theme); renderAllLists();
  }});
</script>
</body>
</html>
"""


class Handler(http.server.BaseHTTPRequestHandler):
    def _send(self, code, ctype, raw):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _authorized(self, parsed):
        supplied = (urllib.parse.parse_qs(parsed.query).get("key") or [""])[0]
        return hashlib.sha256(supplied.encode()).hexdigest() == hashlib.sha256(EDIT_KEY.encode()).hexdigest()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/":
            self._send(200, "text/html; charset=utf-8", VIEWER_HTML.encode("utf-8"))
        elif parsed.path == "/edit":
            if not self._authorized(parsed):
                self._send(403, "text/html; charset=utf-8", b"<h3>Forbidden</h3>")
                return
            self._send(200, "text/html; charset=utf-8", EDITOR_HTML.encode("utf-8"))
        elif parsed.path == "/api/wish":
            self._send(200, "application/json; charset=utf-8", json.dumps(read_wish_data(), ensure_ascii=False).encode("utf-8"))
        elif parsed.path.startswith("/music/"):
            name = os.path.basename(parsed.path)
            target = os.path.join(MUSIC_DIR, name)
            if not os.path.isfile(target):
                self.send_response(404)
                self.end_headers()
                return
            ext = os.path.splitext(name)[1].lower()
            ctype = {".mp3": "audio/mpeg", ".wav": "audio/wav", ".ogg": "audio/ogg", ".m4a": "audio/mp4"}.get(ext, "application/octet-stream")
            with open(target, "rb") as f:
                self._send(200, ctype, f.read())
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        if not self._authorized(parsed):
            self._send(403, "application/json; charset=utf-8", b'{"error":"Invalid edit key"}')
            return
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length)
        if parsed.path == "/api/music":
            params = urllib.parse.parse_qs(parsed.query)
            raw_name = (params.get("name") or ["track.mp3"])[0]
            safe_name = re.sub(r"[^A-Za-z0-9._-]", "_", os.path.basename(raw_name))
            ext = os.path.splitext(safe_name)[1].lower()
            if ext not in (".mp3", ".wav", ".ogg", ".m4a"):
                ext = ".mp3"
            filename = f"wish_song{ext}"
            with open(os.path.join(MUSIC_DIR, filename), "wb") as f:
                f.write(body)
            self._send(200, "application/json; charset=utf-8", json.dumps({"ok": True, "song_url": f"/music/{filename}"}).encode("utf-8"))
            return
        if parsed.path != "/api/wish":
            self.send_response(404)
            self.end_headers()
            return
        try:
            saved = write_wish_data(json.loads(body.decode("utf-8")))
            self._send(200, "application/json; charset=utf-8", json.dumps({"ok": True, "photos_count": len(saved["photos"])}).encode("utf-8"))
        except Exception as exc:
            self._send(400, "application/json; charset=utf-8", json.dumps({"error": str(exc)}).encode("utf-8"))

    def log_message(self, fmt, *args):
        return


if __name__ == "__main__":
    init_db()
    server = http.server.ThreadingHTTPServer((HOST, PORT), Handler)
    url = f"http://127.0.0.1:{PORT}"
    print(f"Viewer: {url}/")
    print(f"Editor: {url}/edit?key={EDIT_KEY}")
    if os.environ.get("NO_BROWSER") != "1":
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
