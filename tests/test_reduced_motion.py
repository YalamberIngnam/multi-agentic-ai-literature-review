from pathlib import Path

WEB_DIR = Path(__file__).resolve().parent.parent / "web"
INDEX_HTML = WEB_DIR / "templates" / "index.html"
STYLE_CSS = WEB_DIR / "static" / "css" / "style.css"
APP_JS = WEB_DIR / "static" / "js" / "app.js"


def test_index_includes_motion_toggle_and_prepaint_script():
    html = INDEX_HTML.read_text(encoding="utf-8")

    assert 'id="motion-toggle-btn"' in html
    assert 'aria-pressed="false"' in html
    assert 'onclick="toggleReducedMotion()"' in html
    assert "ai_coscientist_reduced_motion" in html
    assert "prefers-reduced-motion: reduce" in html


def test_stylesheet_includes_reduced_motion_rules():
    css = STYLE_CSS.read_text(encoding="utf-8")

    assert "@media (prefers-reduced-motion: reduce)" in css
    assert "html.reduce-motion" in css
    assert "animation-duration: 0.01ms !important;" in css
    assert "animation-iteration-count: 1 !important;" in css
    assert "transition-duration: 0.01ms !important;" in css
    assert ".step-card.active" in css
    assert "animation: none !important;" in css


def test_app_js_includes_motion_persistence_and_gated_graph_loop():
    js = APP_JS.read_text(encoding="utf-8")

    assert "function initMotionPreference()" in js
    assert "function toggleReducedMotion()" in js
    assert "function drawKnowledgeGraphFrame()" in js
    assert "function requestGraphRedraw()" in js
    assert "function stopGraphRenderLoop()" in js
    # Ensure startGraphRenderLoop no longer reschedules requestAnimationFrame(render) unconditionally
    assert "graphAnimFrame = requestAnimationFrame(render);" not in js
