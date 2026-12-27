from pathlib import Path

path = Path("main.py")
src = path.read_text(encoding="utf-8")

if "HTML_TEMPLATE =" not in src:
    raise SystemExit("HTML_TEMPLATE not found in main.py — restore from main.py.bak first.")

# 1. Add lock + safe helpers right after app_state
old_state = '''app_state = {
    "is_processing": False,
    "status_text": "Ready.",
    "last_generated_audio": None,
    "last_generated_video": None,
    "error": None,
    "progress": 0,
    "current_task": None
}'''

new_state = old_state + '''
state_lock = threading.Lock()

def set_state(**kwargs):
    with state_lock:
        app_state.update(kwargs)

def normalize_outline(text: str) -> str:
    cleaned = text.replace("**", "").replace("### ", "").replace("## ", "").replace("# ", "")
    cleaned = re.sub(r"(?im)^\\s*chapter\\s+(\\d+)\\s*[:\\-–]\\s*", r"Chapter \\1: ", cleaned)
    return cleaned.strip()
'''

if "state_lock =" not in src and old_state in src:
    src = src.replace(old_state, new_state, 1)

# 2. Ensure Ollama config exists
if "OLLAMA_URL =" not in src:
    target = 'DB_NAME = "narrative_studio_pro.db"'
    replacement = target + '''
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "ollama").lower()
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434/api/chat")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:3b")'''
    if target in src:
        src = src.replace(target, replacement, 1)

# 3. Normalize outline before saving
old_insert = 'cur.execute("INSERT INTO project (topic, outline) VALUES (?, ?)", (topic, outline))'
new_insert = 'outline = normalize_outline(outline)\n            cur.execute("INSERT INTO project (topic, outline) VALUES (?, ?)", (topic, outline))'
if old_insert in src and "normalize_outline(outline)" not in src:
    src = src.replace(old_insert, new_insert, 1)

# 4. Guard against non-empty / corrupt video downloads
old_dl = 'logger.info(f"Downloaded video for scene {idx + 1}")'
new_dl = old_dl + '''
                if not os.path.exists(video_path) or os.path.getsize(video_path) < 1024:
                    logger.error(f"Downloaded video too small/empty for scene {idx + 1}")
                    continue'''
if old_dl in src and "os.path.getsize(video_path)" not in src:
    src = src.replace(old_dl, new_dl, 1)

path.write_text(src, encoding="utf-8")
print("Patched main.py successfully.")