# AGENTS.md

## Scope and entrypoint
- This project is a single-file Streamlit app; most behavior lives in `app.py`.
- Start reading in this order: `README.md` -> `app.py` (`LESSONS`, `SYSTEM_PROMPT`, helper funcs) -> `requirements.txt`.
- There is no backend service boundary yet; UI, prompting, and state live together in one process.

## Architecture and data flow (what drives what)
- `LESSONS` in `app.py` is the content source of truth (sidebar lesson buttons + tab 1 lesson rendering + example actions).
- `st.session_state` is the app state layer; key fields: `chat_history`, `active_lesson`, `playground_code`, `feedback_result`.
- AI calls flow through `get_ai_response(messages, api_key)` using LiteLLM `completion(...)`; all chat/code-feedback paths eventually call this.
- Code feedback is just a specialized prompt wrapper in `get_code_feedback(...)`, not a separate model/tool chain.
- External Strudel playback is URL-based (`https://strudel.cc/#{encoded_code}`), so playground output is shareable by hash fragment.

## External integrations and dependencies
- LLM provider path: Gemini via LiteLLM (`model="gemini/gemini-3-flash-preview"` in `app.py`).
- Secret loading: `.env` via `python-dotenv` + sidebar override text input (`GEMINI_API_KEY`).
- Runtime deps are declared in `requirements.txt`; `pyproject.toml` currently does not mirror them (`dependencies = []`).
- UI uses raw HTML/CSS (`st.markdown(..., unsafe_allow_html=True)`) and regex-based message formatting in `format_ai_message(...)`.

## Project-specific conventions to preserve
- Product voice is German-first: `SYSTEM_PROMPT` says answer in German unless user writes in English.
- Lesson content and quick prompts are explicitly beginner-oriented and music-specific; keep copy concrete and example-heavy.
- Styling convention is centralized in the top CSS block of `app.py`; new UI elements should follow existing classes (`.section-header`, `.chat-ai`, `.tip-box`).
- Pattern examples are Strudel snippets shown as executable text, often copied into playground via state updates.

## Developer workflows (current, discoverable)
- Install and run (from `README.md`):
  - `pip install -r requirements.txt`
  - set `GEMINI_API_KEY` in `.env` (README references `.env.example`, but only `.env` is present in root)
  - `streamlit run app.py`
- There is no test suite/config in repo right now; validation is manual through Streamlit tabs and API-keyed AI actions.

## Safe change strategy for agents
- For feature work, prefer adding small helper functions over expanding inline tab blocks further.
- When changing AI behavior, update both `SYSTEM_PROMPT` and the specific caller prompt (for example `get_code_feedback`) to avoid tone drift.
- If you add new lesson IDs, update only `LESSONS`; navigation and rendering derive from that list automatically.
- Preserve session-state keys to avoid breaking cross-tab interactions (example: "In Playground" and "In Chat fragen" flows).
