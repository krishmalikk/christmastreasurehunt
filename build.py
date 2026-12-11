"""Builds index.html from src.html + config.json (config is base64-encoded so answers aren't readable in page source).
Photos listed in config.json are inlined as data URIs, so index.html is a single self-contained file.

Usage: python3 build.py
"""
import base64, json, pathlib

here = pathlib.Path(__file__).parent
cfg = json.loads((here / "config.json").read_text(encoding="utf-8"))

def inline(photo):
    path = here / photo["src"]
    mime = "image/png" if path.suffix.lower() == ".png" else "image/jpeg"
    return {**photo, "src": f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()}

photos = cfg.get("photos", {})
for key, val in photos.items():
    photos[key] = [inline(p) for p in val] if isinstance(val, list) else inline(val)

if "buddy" in cfg:
    cfg["buddy"] = inline(cfg["buddy"])

b64 = base64.b64encode(json.dumps(cfg, ensure_ascii=False).encode("utf-8")).decode()
html = (here / "src.html").read_text(encoding="utf-8").replace("__CONFIG__", b64)
(here / "index.html").write_text(html, encoding="utf-8")
print(f"Built index.html ({len(html) // 1024} KB)")
