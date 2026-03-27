import streamlit as st
import os
from dotenv import load_dotenv
from litellm import completion
import litellm
import json

load_dotenv()
litellm._turn_on_debug()

# ─── Page Config ────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Strudel AI Tutor",
    page_icon="🎵",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=DM+Sans:wght@300;400;600&display=swap');

  /* Root theme */
  :root {
    --bg: #f6f8fc;
    --surface: #ffffff;
    --surface2: #f8fafc;
    --accent: #4f46e5;
    --accent2: #0891b2;
    --accent3: #d97706;
    --text: #0f172a;
    --muted: #64748b;
    --border: #e2e8f0;
    --code-bg: #f1f5f9;
  }

  /* Global */
  .stApp { background: var(--bg); font-family: 'DM Sans', sans-serif; color: var(--text); height: 100vh; overflow: hidden; }
  .main .block-container { padding: 0.6rem 1rem; max-width: 1240px; height: 100vh; overflow: hidden; }
  [data-testid="stSidebarContent"] { height: 100vh; overflow-y: auto; padding-top: 0.4rem; }
  [data-testid="stVerticalBlock"] { gap: 0.45rem; }
  p, ul, ol { margin: 0.28rem 0 !important; }

  /* Hide default streamlit branding */
  #MainMenu, footer, header { visibility: hidden; }

  /* Sidebar */
  [data-testid="stSidebar"] {
    background: var(--surface) !important;
    border-right: 1px solid var(--border);
  }
  [data-testid="stSidebar"] .stMarkdown { color: var(--text) !important; }

  /* Custom header */
  .app-header {
    display: flex; align-items: center; gap: 1rem;
    padding: 0.25rem 0 0.55rem;
    border-bottom: 1px solid var(--border);
    margin-bottom: 0.55rem;
  }
  .app-header h1 {
    font-family: 'Space Mono', monospace;
    font-size: 1.35rem; font-weight: 700;
    background: linear-gradient(135deg, var(--accent), var(--accent2));
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    margin: 0; padding: 0;
  }
  .app-header .subtitle { color: var(--muted); font-size: 0.78rem; }

  /* Lesson cards */
  .lesson-card {
    background: var(--surface2);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 0.75rem;
    margin-bottom: 0.45rem;
    cursor: pointer;
    transition: border-color 0.2s, transform 0.2s;
  }
  .lesson-card:hover { border-color: var(--accent); transform: translateY(-1px); }
  .lesson-card.active { border-color: var(--accent2); background: #eef2ff; }
  .lesson-title { font-family: 'Space Mono', monospace; font-size: 0.9rem; color: var(--accent2); }
  .lesson-desc { font-size: 0.82rem; color: var(--muted); margin-top: 0.3rem; }
  .lesson-badge {
    display: inline-block; padding: 2px 8px; border-radius: 20px;
    font-size: 0.7rem; font-weight: 600;
    background: var(--accent); color: white; margin-bottom: 0.4rem;
  }

  /* Code block */
  .strudel-code {
    background: var(--code-bg);
    border: 1px solid var(--border);
    border-left: 3px solid var(--accent);
    border-radius: 6px;
    padding: 0.7rem 0.9rem;
    font-family: 'Space Mono', monospace;
    font-size: 0.8rem;
    color: #4338ca;
    white-space: pre-wrap;
    margin: 0.35rem 0;
  }

  /* Chat messages */
  .chat-user {
    background: #eef2ff;
    border: 1px solid #c7d2fe;
    border-radius: 12px 12px 4px 12px;
    padding: 0.55rem 0.75rem;
    margin: 0.2rem 0 0.2rem auto;
    max-width: 80%;
    font-size: 0.9rem;
  }
  .chat-ai {
    background: var(--surface2);
    border: 1px solid var(--border);
    border-radius: 12px 12px 12px 4px;
    padding: 0.55rem 0.75rem;
    margin: 0.2rem 0;
    max-width: 88%;
    font-size: 0.9rem;
  }
  .chat-ai code {
    font-family: 'Space Mono', monospace;
    background: #eef2ff;
    padding: 2px 6px;
    border-radius: 4px;
    color: #1d4ed8;
    font-size: 0.82rem;
  }
  .chat-label {
    font-size: 0.68rem;
    color: var(--muted);
    margin-bottom: 0.18rem;
    font-family: 'Space Mono', monospace;
    text-transform: uppercase;
    letter-spacing: 0.05em;
  }

  /* Playground area */
  .playground-header {
    font-family: 'Space Mono', monospace;
    color: var(--accent3);
    font-size: 0.74rem;
    border-bottom: 1px solid var(--border);
    padding-bottom: 0.32rem;
    margin-bottom: 0.4rem;
  }

  /* Strudel embed */
  .strudel-embed {
    border-radius: 10px;
    overflow: hidden;
    border: 1px solid var(--border);
  }

  /* Buttons */
  .stButton > button {
    background: linear-gradient(135deg, var(--accent), #6d28d9) !important;
    color: white !important; border: none !important;
    border-radius: 8px !important; font-family: 'Space Mono', monospace !important;
    font-size: 0.78rem !important; font-weight: 700 !important;
    letter-spacing: 0.03em !important;
    padding: 0.35rem 0.75rem !important;
    transition: opacity 0.2s !important;
  }
  .stButton > button:hover { opacity: 0.85 !important; }

  /* Text inputs */
  .stTextArea textarea, .stTextInput input {
    background: var(--surface2) !important;
    border: 1px solid var(--border) !important;
    color: var(--text) !important;
    border-radius: 8px !important;
    font-family: 'Space Mono', monospace !important;
    font-size: 0.85rem !important;
  }
  .stTextArea textarea:focus, .stTextInput input:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 2px rgba(124, 58, 237, 0.2) !important;
  }

  /* Section headers */
  .section-header {
    font-family: 'Space Mono', monospace;
    font-size: 0.7rem;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: var(--muted);
    margin: 0.55rem 0 0.35rem;
  }

  /* Info box */
  .info-box {
    background: #eff6ff;
    border: 1px solid #bfdbfe;
    border-radius: 8px;
    padding: 0.55rem 0.75rem;
    font-size: 0.8rem;
    color: #1e3a8a;
    margin: 0.5rem 0;
  }

  /* Tip box */
  .tip-box {
    background: #fffbeb;
    border: 1px solid var(--accent3);
    border-radius: 8px;
    padding: 0.55rem 0.75rem;
    font-size: 0.8rem;
    color: #92400e;
    margin: 0.5rem 0;
  }

  /* Tabs */
  .stTabs [data-baseweb="tab-list"] {
    background: transparent !important;
    border-bottom: 1px solid var(--border) !important;
    gap: 0 !important;
  }
  .stTabs [data-baseweb="tab"] {
    font-family: 'Space Mono', monospace !important;
    font-size: 0.72rem !important;
    color: var(--muted) !important;
    background: transparent !important;
    border: none !important;
    text-transform: uppercase !important;
    letter-spacing: 0.06em !important;
    padding: 0.34rem 0.8rem !important;
  }
  .stTabs [data-baseweb="tab-panel"] {
    height: calc(100vh - 170px);
    overflow-y: auto;
    overflow-x: hidden;
    padding-right: 0.2rem;
  }
  .stTabs [aria-selected="true"] {
    color: var(--accent2) !important;
    border-bottom: 2px solid var(--accent2) !important;
  }

  /* Selectbox */
  .stSelectbox > div > div {
    background: var(--surface2) !important;
    border: 1px solid var(--border) !important;
    color: var(--text) !important;
  }

  /* Spinner */
  .stSpinner > div { border-top-color: var(--accent) !important; }

  /* Scrollbar */
  ::-webkit-scrollbar { width: 6px; }
  ::-webkit-scrollbar-track { background: var(--bg); }
  ::-webkit-scrollbar-thumb { background: var(--border); border-radius: 3px; }
  ::-webkit-scrollbar-thumb:hover { background: var(--muted); }
</style>
""", unsafe_allow_html=True)

# ─── Lessons Data ────────────────────────────────────────────────────────────
LESSONS = [
    {
        "id": "intro",
        "title": "Was ist Strudel?",
        "badge": "Einführung",
        "desc": "Live Coding & Grundkonzepte",
        "icon": "🌀",
        "concept": """
Strudel ist ein Live-Coding-Umfeld für Musik — direkt im Browser, basierend auf der **Tidal Cycles**-Philosophie.

**Kernidee:** Du schreibst Muster (Patterns) in Text, die in Echtzeit Klang erzeugen. Kein Play-Button nötig — Code *ist* Musik.

**Warum Strudel?**
- 🌐 Läuft komplett im Browser (strudel.cc)
- 🔄 Live-Änderungen ohne Pause
- 🎵 Patterns = musikalische Strukturen
- 💻 Anfängerfreundlich, mächtig für Profis

**Dein erstes Muster:**
```
note("c e g").sound("piano")
```
Das spielt einen C-Dur-Akkord, Note für Note, in einer Schleife.
        """,
        "examples": [
            {"label": "Erster Sound", "code": 'note("c e g").sound("piano")'},
            {"label": "Beat mit BD/SD", "code": 's("bd sd bd sd")'},
            {"label": "Mehrere Spuren", "code": 'stack(\n  s("bd ~ sd ~"),\n  note("c3 e3 g3 a3").sound("piano")\n)'},
        ]
    },
    {
        "id": "mini",
        "title": "Mini-Notation",
        "badge": "Grundlagen",
        "desc": "Rhythmische Patterns mit Text",
        "icon": "⏱️",
        "concept": """
Die **Mini-Notation** ist das Herzstück von Strudel. Mit einfachen Symbolen erzeugst du komplexe Rhythmen.

**Grundregeln:**
| Symbol | Bedeutung | Beispiel |
|--------|-----------|---------|
| Leerzeichen | Beats teilen | `"bd sd"` = 2 Beats |
| `~` | Pause | `"bd ~ sd ~"` |
| `[ ]` | Subpattern | `"bd [sd sd]"` = BD + 2 SD |
| `*N` | Wiederholen | `"bd*4"` = 4 Kicks |
| `,` | Parallel | `"[bd,hh]"` |
| `<  >` | Alternierend | `"<bd sd>"` = abwechselnd |

**Wichtig:** Alles in `""` ist ein Pattern — die Länge eines Cycles ist immer gleich, egal wie viele Noten drin sind.
        """,
        "examples": [
            {"label": "Basis Groove", "code": 's("bd ~ sd ~")'},
            {"label": "Subpattern", "code": 's("bd [sd sd] bd ~")'},
            {"label": "Wiederholung", "code": 's("hh*8")'},
            {"label": "Parallel", "code": 's("[bd, hh*4, ~ sd]")'},
            {"label": "Alternierend", "code": 's("<bd cp> sd ~ <hh oh>")'},
        ]
    },
    {
        "id": "sounds",
        "title": "Sounds & Synths",
        "badge": "Klanggestaltung",
        "desc": "Samples, Synthesizer und Noten",
        "icon": "🎹",
        "concept": """
Strudel hat zwei Klangquellen: **Samples** (aufgenommene Sounds) und **Synthesizer** (generierte Töne).

**Samples mit `s()`:**
```js
s("bd sd hh")        // Drums: bassdrum, snare, hihat
s("piano:0 piano:3") // Piano-Varianten (0-basiert)
```

**Noten mit `note()`:**
```js
note("c d e f g")      // Buchstaben (c-b)
note("60 62 64")       // MIDI-Nummern
note("c4 e4 g4")       // Mit Oktave
note("c db eb f gb")   // Kreuze/Bes mit b
```

**Synth wählen:**
```js
note("c e g").sound("sine")   // Sinuswelle
note("c e g").sound("sawtooth") // Sägezahn
note("c e g").sound("triangle") // Dreieck
```

**Kombination:**
```js
note("c3 e3 g3").sound("piano")
```
        """,
        "examples": [
            {"label": "Sample-Varianten", "code": 's("piano:0 piano:2 piano:4 piano:6")'},
            {"label": "Noten + Sound", "code": 'note("c d e f g a b c5").sound("piano")'},
            {"label": "Synthesizer", "code": 'note("c3 e3 g3 b3").sound("sawtooth").lpf(800)'},
            {"label": "Drum Kit", "code": 's("bd*2 [~ sd] hh*4 oh:2")'},
        ]
    },
    {
        "id": "effects",
        "title": "Effekte & Filter",
        "badge": "Sound Design",
        "desc": "Reverb, Delay, Filter und mehr",
        "icon": "🎛️",
        "concept": """
Effekte werden als **Method-Chaining** nach dem Pattern angehängt.

**Wichtige Effekte:**

| Effekt | Parameter | Beschreibung |
|--------|-----------|-------------|
| `.reverb(n)` | 0-1 | Hallraum |
| `.delay(n)` | 0-1 | Echo |
| `.lpf(hz)` | 100-20000 | Tiefpassfilter |
| `.hpf(hz)` | 100-20000 | Hochpassfilter |
| `.gain(n)` | 0-2 | Lautstärke |
| `.pan(n)` | -1 bis 1 | Stereo-Position |
| `.speed(n)` | 0.1-4 | Abspielgeschwindigkeit |
| `.crush(n)` | 1-16 | Bit-Crusher |

**Pattern als Parameter:**
Effekte können selbst Patterns sein!
```js
s("bd sd").reverb("<0 0.5 0.8>")
```
        """,
        "examples": [
            {"label": "Reverb", "code": 'note("c e g c5").sound("piano").reverb(0.7)'},
            {"label": "Delay + Filter", "code": 's("bd sd hh").delay(0.3).lpf(2000)'},
            {"label": "Pattern-Effekt", "code": 'note("c3 e3 g3").sound("sawtooth").lpf("<400 800 1600 3200>")'},
            {"label": "Panorama", "code": 's("hh*8").pan(sine)'},
        ]
    },
    {
        "id": "patterns",
        "title": "Pattern-Transformation",
        "badge": "Fortgeschritten",
        "desc": "Patterns manipulieren und kombinieren",
        "icon": "🔀",
        "concept": """
Strudel bietet mächtige Funktionen um Patterns zu verändern.

**Wichtige Transformationen:**

```js
// Umkehren
note("c d e f").rev()

// Geschwindigkeit
note("c d e f").fast(2)   // doppelt so schnell
note("c d e f").slow(2)   // halb so schnell

// Verschieben
note("c d e f").early(0.25) // um 1/4 vorverlegen
note("c d e f").late(0.5)   // um 1/2 verzögern

// Zufall
note("c d e f").scramble(4)   // Blöcke shuffeln
note("c d e f").shuffle()      // zufällig mischen

// Mehrspurig
stack(
  s("bd ~ sd ~"),
  note("c3 e3").sound("piano"),
  s("hh*4").gain(0.6)
)
```

**Funktionen auf Patterns:**
```js
sine   // Sinuswelle als Pattern (0-1)
rand   // Zufallswerte
perlin // Perlin-Rauschen
```
        """,
        "examples": [
            {"label": "Rev + Fast", "code": 'note("c d e f g").sound("piano").rev().fast(2)'},
            {"label": "Stack-Kombo",
             "code": 'stack(\n  s("bd ~ sd ~"),\n  note("c3 e3 g3 a3").sound("piano").slow(2),\n  s("hh*8").gain(0.5)\n)'},
            {"label": "Sine-Pan", "code": 's("hh*16").pan(sine).gain(0.7)'},
            {"label": "Random Gain", "code": 's("bd sd hh oh").gain(rand)'},
        ]
    },
    {
        "id": "scales",
        "title": "Skalen & Akkorde",
        "badge": "Musiktheorie",
        "desc": "Tonleitern und Harmonie",
        "icon": "🎼",
        "concept": """
Strudel hat eingebaute Unterstützung für musikalische Skalen.

**scale() Funktion:**
```js
note("0 1 2 3 4 5 6 7").scale("C:major")
note("0 2 4").scale("A:minor")
note("0 1 2 3").scale("D:dorian")
```

**Verfügbare Skalen:**
- `major`, `minor`
- `dorian`, `phrygian`, `lydian`, `mixolydian`
- `pentatonic`, `blues`
- `chromatic`

**Akkorde mit chord():**
```js
chord("<C Am F G>").sound("piano")
```

**Transponieren:**
```js
note("c e g").add(7)   // eine Quinte höher
note("c e g").add("<0 3 7>")  // Pattern aus Transpositionen
```
        """,
        "examples": [
            {"label": "Major Skala", "code": 'note("0 1 2 3 4 5 6 7").scale("C:major").sound("piano")'},
            {"label": "Minor Arpeggio", "code": 'note("0 2 4 7").fast(2).scale("A:minor").sound("piano")'},
            {"label": "Akkordfolge", "code": 'chord("<C Am F G>").sound("piano").slow(2)'},
            {"label": "Pentatonik", "code": 'note("0 2 4 7 9").scale("G:pentatonic").sound("piano").fast(1.5)'},
        ]
    },
]

# ─── System Prompt ─────────────────────────────────────────────────────────
SYSTEM_PROMPT = """Du bist ein erfahrener Strudel Live Coding Tutor. Strudel ist ein browser-basiertes Live-Coding-Tool für Musik (strudel.cc), basierend auf Tidal Cycles.

Deine Aufgaben:
1. Erkläre Strudel-Konzepte klar und verständlich auf Deutsch
2. Gib immer konkrete, lauffähige Code-Beispiele in Strudel-Syntax
3. Gib konstruktives Feedback zu Code
4. Erkläre was Code-Snippets klanglich erzeugen
5. Schlage Variationen und Verbesserungen vor

Strudel-Basics zum Merken:
- s("bd sd") = Sample-Pattern (Drums etc.)
- note("c e g").sound("piano") = Noten + Instrument
- stack(...) = Mehrere Patterns parallel
- Mini-Notation: ~ = Pause, [] = Subpattern, *N = wiederholen, <> = alternierend
- Effekte als Methoden: .reverb(), .delay(), .lpf(), .hpf(), .gain()
- Transformationen: .fast(), .slow(), .rev(), .early(), .late()
- Skalen: .scale("C:major"), chord("<C Am F G>")

Formatierung:
- Code immer in ```strudel ``` Codeblöcke
- Kurze, prägnante Erklärungen
- Emojis sparsam für bessere Lesbarkeit
- Wenn du Code verbesserst, erkläre was du geändert hast

Antworte immer auf Deutsch, außer der User schreibt auf Englisch."""


# ─── AI Helper ─────────────────────────────────────────────────────────────
def get_ai_response(messages, api_key):
    """Call Gemini via LiteLLM."""
    try:
        response = completion(
            model="gemini/gemini-3-flash-preview",
            api_key=api_key,
            messages=[{"role": "system", "content": SYSTEM_PROMPT}] + messages,
            temperature=0.7,
            max_tokens=1500,
        )
        return response.choices[0].message.content, None
    except Exception as e:
        return None, str(e)


def get_code_feedback(code, api_key):
    """Get specific feedback for a code snippet."""
    prompt = f"""Analysiere diesen Strudel-Code und gib Feedback:

```strudel
{code}
```

Beantworte:
1. Was erzeugt dieser Code klanglich?
2. Gibt es Verbesserungspotenzial?
3. Schlage 2-3 interessante Variationen vor."""

    return get_ai_response([{"role": "user", "content": prompt}], api_key)


# ─── UI Components ─────────────────────────────────────────────────────────
def render_header():
    st.markdown("""
    <div class="app-header">
        <span style="font-size: 2rem">🎵</span>
        <div>
            <h1>Strudel AI Tutor</h1>
            <div class="subtitle">Live Coding lernen mit Gemini AI · strudel.cc</div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_code_block(code):
    st.markdown(f'<div class="strudel-code">{code}</div>', unsafe_allow_html=True)


def render_strudel_embed(code=""):
    """Embed the Strudel REPL as iframe."""
    import urllib.parse
    encoded = urllib.parse.quote(code)
    iframe_html = f"""
    <div class="strudel-embed">
        <iframe 
            src="https://strudel.cc/#" 
            width="100%" 
            height="220"
            style="border: none; background: #ffffff;"
            allow="autoplay; microphone"
            title="Strudel REPL">
        </iframe>
    </div>
    <div class="tip-box">
        💡 <strong>Tipp:</strong> Öffne <a href="https://strudel.cc" target="_blank" style="color: #b45309;">strudel.cc</a> im Browser, kopiere den Code und drücke <code>Ctrl+Enter</code> um ihn abzuspielen!
    </div>
    """
    st.markdown(iframe_html, unsafe_allow_html=True)


def format_ai_message(content):
    """Format AI message with code highlighting."""
    import re
    # Replace ```strudel ... ``` with styled code blocks
    content = re.sub(
        r'```(?:strudel|js|javascript)?\n?(.*?)```',
        lambda m: f'<div class="strudel-code">{m.group(1).strip()}</div>',
        content,
        flags=re.DOTALL
    )
    # Bold
    content = re.sub(r'\*\*(.*?)\*\*', r'<strong style="color: #c4b5fd">\1</strong>', content)
    # Inline code
    content = re.sub(r'`([^`]+)`', r'<code>\1</code>', content)
    # Newlines
    content = content.replace('\n', '<br>')
    return content


# ─── Session State ──────────────────────────────────────────────────────────
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "active_lesson" not in st.session_state:
    st.session_state.active_lesson = "intro"
if "playground_code" not in st.session_state:
    st.session_state.playground_code = 'note("c e g").sound("piano")'
if "feedback_result" not in st.session_state:
    st.session_state.feedback_result = None

# ─── Sidebar ────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="section-header">⚙ Konfiguration</div>', unsafe_allow_html=True)

    api_key = st.text_input(
        "Gemini API Key",
        value=os.getenv("GEMINI_API_KEY", ""),
        type="password",
        placeholder="AIza...",
        help="Dein Google Gemini API Key"
    )

    if not api_key:
        st.markdown("""
        <div class="info-box">
            🔑 API Key benötigt.<br>
            Hol dir einen kostenlosen Key auf<br>
            <a href="https://aistudio.google.com" target="_blank" style="color:#1e3a8a">aistudio.google.com</a>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown('<div class="info-box">✅ API Key gesetzt</div>', unsafe_allow_html=True)

    st.markdown('<div class="section-header">📚 Lektionen</div>', unsafe_allow_html=True)

    for lesson in LESSONS:
        is_active = st.session_state.active_lesson == lesson["id"]
        card_class = "lesson-card active" if is_active else "lesson-card"

        if st.button(
                f"{lesson['icon']} {lesson['title']}",
                key=f"lesson_{lesson['id']}",
                use_container_width=True
        ):
            st.session_state.active_lesson = lesson["id"]
            st.rerun()

    st.markdown('<div class="section-header">🔗 Links</div>', unsafe_allow_html=True)
    st.markdown("""
    - [🌐 strudel.cc](https://strudel.cc) — Live REPL
    - [📖 Dokumentation](https://strudel.cc/learn) 
    - [🎵 Samples Liste](https://strudel.cc/learn/samples/)
    """)

# ─── Main Content ────────────────────────────────────────────────────────────
render_header()

tab1, tab2, tab3 = st.tabs(["📖 LEKTIONEN", "💬 AI TUTOR CHAT", "🛠️ CODE PLAYGROUND"])

# ══════════════════════════════════════════════════════════════
# TAB 1: Lektionen
# ══════════════════════════════════════════════════════════════
with tab1:
    active = next(l for l in LESSONS if l["id"] == st.session_state.active_lesson)

    col1, col2 = st.columns([3, 2])

    with col1:
        st.markdown(f"""
        <div style="margin-bottom: 1rem">
            <span class="lesson-badge">{active['badge']}</span>
            <h2 style="font-family: 'Space Mono', monospace; color: #0f172a; margin: 0.3rem 0 0.8rem; font-size: 1.4rem">
                {active['icon']} {active['title']}
            </h2>
        </div>
        """, unsafe_allow_html=True)

        # Render concept text
        st.markdown(active["concept"])

    with col2:
        st.markdown('<div class="playground-header">▶ CODE-BEISPIELE</div>', unsafe_allow_html=True)

        for ex in active["examples"]:
            with st.expander(f"🎵 {ex['label']}"):
                render_code_block(ex['code'])

                col_a, col_b = st.columns(2)
                with col_a:
                    if st.button("📋 In Playground", key=f"to_playground_{ex['label']}"):
                        st.session_state.playground_code = ex["code"]
                        st.success("→ Playground!")
                with col_b:
                    if st.button("💬 Erklären", key=f"explain_{ex['label']}"):
                        if not api_key:
                            st.error("API Key fehlt!")
                        else:
                            with st.spinner("Analysiere..."):
                                msg = f"Erkläre mir diesen Strudel-Code:\n```strudel\n{ex['code']}\n```"
                                response, error = get_ai_response(
                                    [{"role": "user", "content": msg}], api_key
                                )
                                if response:
                                    st.session_state.chat_history.append({"role": "user", "content": msg})
                                    st.session_state.chat_history.append({"role": "assistant", "content": response})
                                    st.info("💬 Antwort im Chat-Tab!")

    # Navigation
    st.markdown("---")
    nav_col1, nav_col2, nav_col3 = st.columns([1, 2, 1])
    lesson_ids = [l["id"] for l in LESSONS]
    current_idx = lesson_ids.index(st.session_state.active_lesson)

    with nav_col1:
        if current_idx > 0:
            if st.button("← Vorherige"):
                st.session_state.active_lesson = lesson_ids[current_idx - 1]
                st.rerun()

    with nav_col2:
        st.markdown(
            f'<div style="text-align:center; color: var(--muted); font-size: 0.82rem; padding-top: 0.6rem">Lektion {current_idx + 1} / {len(LESSONS)}</div>',
            unsafe_allow_html=True)

    with nav_col3:
        if current_idx < len(LESSONS) - 1:
            if st.button("Nächste →"):
                st.session_state.active_lesson = lesson_ids[current_idx + 1]
                st.rerun()

# ══════════════════════════════════════════════════════════════
# TAB 2: AI Chat
# ══════════════════════════════════════════════════════════════
with tab2:
    chat_col, info_col = st.columns([3, 1])

    with info_col:
        st.markdown('<div class="section-header">💡 Frag mich z.B.</div>', unsafe_allow_html=True)

        quick_prompts = [
            "Wie mache ich einen 4/4 Drumbeat?",
            "Was ist der Unterschied zwischen s() und note()?",
            "Zeig mir einen einfachen Bass-Pattern",
            "Wie füge ich Reverb hinzu?",
            "Was bedeutet *4 in der Mini-Notation?",
            "Erstelle einen Ambient-Sound",
        ]

        for prompt in quick_prompts:
            if st.button(f"→ {prompt}", key=f"quick_{prompt}", use_container_width=True):
                if not api_key:
                    st.error("API Key fehlt!")
                else:
                    st.session_state.chat_history.append({"role": "user", "content": prompt})
                    with st.spinner(""):
                        response, error = get_ai_response(st.session_state.chat_history, api_key)
                        if response:
                            st.session_state.chat_history.append({"role": "assistant", "content": response})
                    st.rerun()

        if st.button("🗑️ Chat leeren", use_container_width=True):
            st.session_state.chat_history = []
            st.rerun()

    with chat_col:
        # Chat display
        chat_container = st.container()

        with chat_container:
            if not st.session_state.chat_history:
                st.markdown("""
                <div style="text-align: center; padding: 3rem; color: #4b5563">
                <div style="text-align: center; padding: 1.15rem; color: #4b5563">
                    <div style="font-size: 3rem; margin-bottom: 1rem">🎵</div>
                    <div style="font-family: 'Space Mono', monospace; font-size: 0.9rem">
                        Dein Strudel-Tutor wartet auf dich!<br>
                        <span style="color: #6b7280; font-size: 0.78rem">Stell eine Frage oder nutze die Quick-Prompts →</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            else:
                for msg in st.session_state.chat_history:
                    if msg["role"] == "user":
                        st.markdown(f"""
                        <div style="display:flex; justify-content:flex-end; margin: 0.5rem 0">
                            <div>
                                <div class="chat-label" style="text-align:right">Du</div>
                                <div class="chat-user">{msg['content']}</div>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                    else:
                        st.markdown(f"""
                        <div style="margin: 0.5rem 0">
                            <div class="chat-label">🎵 Strudel AI Tutor</div>
                            <div class="chat-ai">{format_ai_message(msg['content'])}</div>
                        </div>
                        """, unsafe_allow_html=True)

        # Input
        st.markdown("---")
        input_col, btn_col = st.columns([5, 1])
        with input_col:
            user_input = st.text_input(
                "Frage",
                placeholder="Frag mich alles über Strudel...",
                label_visibility="collapsed",
                key="chat_input"
            )
        with btn_col:
            send = st.button("Senden", use_container_width=True)

        if (send or user_input) and user_input and api_key:
            st.session_state.chat_history.append({"role": "user", "content": user_input})
            with st.spinner("Denke nach..."):
                response, error = get_ai_response(st.session_state.chat_history, api_key)
                if response:
                    st.session_state.chat_history.append({"role": "assistant", "content": response})
                elif error:
                    st.error(f"Fehler: {error}")
            st.rerun()
        elif send and not api_key:
            st.error("Bitte zuerst API Key eingeben!")

# ══════════════════════════════════════════════════════════════
# TAB 3: Code Playground
# ══════════════════════════════════════════════════════════════
with tab3:
    play_col, fb_col = st.columns([1, 1])

    with play_col:
        st.markdown('<div class="playground-header">✏️ DEIN STRUDEL CODE</div>', unsafe_allow_html=True)

        code_input = st.text_area(
            "Code",
            value=st.session_state.playground_code,
            height=170,
            label_visibility="collapsed",
            key="playground_textarea",
            help="Schreibe deinen Strudel-Code hier"
        )

        p1, p2, p3 = st.columns(3)
        with p1:
            if st.button("🔍 AI Feedback", use_container_width=True):
                if not api_key:
                    st.error("API Key fehlt!")
                elif code_input.strip():
                    st.session_state.playground_code = code_input
                    with st.spinner("Analysiere Code..."):
                        response, error = get_code_feedback(code_input, api_key)
                        if response:
                            st.session_state.feedback_result = response
                        elif error:
                            st.error(f"Fehler: {error}")

        with p2:
            if st.button("💬 In Chat fragen", use_container_width=True):
                msg = f"Kannst du mir diesen Strudel-Code erklären und verbessern?\n```strudel\n{code_input}\n```"
                st.session_state.chat_history.append({"role": "user", "content": msg})
                if api_key:
                    with st.spinner(""):
                        response, error = get_ai_response(st.session_state.chat_history, api_key)
                        if response:
                            st.session_state.chat_history.append({"role": "assistant", "content": response})
                st.info("Antwort im Chat-Tab!")

        with p3:
            if st.button("🗑️ Reset", use_container_width=True):
                st.session_state.playground_code = 'note("c e g").sound("piano")'
                st.session_state.feedback_result = None
                st.rerun()

        # Strudel Link
        import urllib.parse

        encoded_code = urllib.parse.quote(code_input or "")
        strudel_url = f"https://strudel.cc/#{encoded_code}"

        st.markdown(f"""
        <div style="margin-top: 1rem">
            <a href="{strudel_url}" target="_blank" style="
                display: inline-block;
                background: linear-gradient(135deg, #06b6d4, #0891b2);
                color: white; text-decoration: none;
                padding: 0.5rem 1.2rem;
                border-radius: 8px;
                font-family: 'Space Mono', monospace;
                font-size: 0.8rem; font-weight: 700;
            ">▶ IN STRUDEL ÖFFNEN</a>
        </div>
        <div class="tip-box" style="margin-top: 0.8rem">
            💡 Klick den Button oben um deinen Code direkt in Strudel zu öffnen und abzuspielen!
        </div>
        """, unsafe_allow_html=True)

    with fb_col:
        st.markdown('<div class="playground-header">🤖 AI FEEDBACK</div>', unsafe_allow_html=True)

        if st.session_state.feedback_result:
            st.markdown(f"""
            <div class="chat-ai" style="height: 260px; overflow-y: auto">
                {format_ai_message(st.session_state.feedback_result)}
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div style="
                height: 260px; display: flex; align-items: center; justify-content: center;
                background: var(--surface2); border: 1px dashed var(--border);
                border-radius: 10px; color: var(--muted); text-align: center;
                font-size: 0.85rem; font-family: 'Space Mono', monospace;
            ">
                <div>
                    Schreib Code links<br>und klick<br>
                    <strong style="color: #a78bfa">🔍 AI Feedback</strong>
                </div>
            </div>
            """, unsafe_allow_html=True)

        # Schnelle Vorlagen
        st.markdown('<div class="section-header" style="margin-top: 1rem">📝 SCHNELL-VORLAGEN</div>',
                    unsafe_allow_html=True)

        templates = {
            "🥁 Drum Loop": 's("bd ~ sd ~").stack(s("hh*8").gain(0.5))',
            "🎹 Arpeggio": 'note("0 2 4 7").scale("C:major").sound("piano").fast(2)',
            "🌊 Ambient": 'note("c3 e3 g3 b3").sound("sawtooth").lpf(600).reverb(0.9).slow(2)',
            "🎸 Bass": 'note("c2 ~ c2 g2").sound("sawtooth").lpf(300).gain(0.8)',
        }

        for name, tpl_code in templates.items():
            if st.button(name, key=f"tpl_{name}", use_container_width=True):
                st.session_state.playground_code = tpl_code
                st.rerun()
