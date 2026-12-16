import json
import os
import re
import shutil
import socket
import subprocess
import sys
import threading
import time
import pytest
import uvicorn
from fastapi.testclient import TestClient

from web.app import app

client = TestClient(app)


def _find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _find_playwright_python() -> str | None:
    try:
        import playwright  # noqa: F401
        return sys.executable
    except ImportError:
        pass

    candidate = "/opt/jules/playwright/bin/python"
    if os.path.exists(candidate):
        return candidate

    which_pw = shutil.which("playwright")
    if which_pw:
        return sys.executable
    return None


def test_knowledge_graph_html_accessibility_semantics():
    resp = client.get("/")
    assert resp.status_code == 200
    html = resp.text

    # Canvas accessibility attributes
    canvas_match = re.search(r"<canvas[^>]*id=\"knowledge-graph-canvas\"[^>]*>", html, re.S)
    assert canvas_match is not None, "Canvas #knowledge-graph-canvas not found"
    canvas_tag = canvas_match.group(0)
    assert 'role="img"' in canvas_tag
    assert 'tabindex="0"' in canvas_tag
    assert 'aria-label=' in canvas_tag
    assert 'aria-describedby="knowledge-graph-description"' in canvas_tag

    # Description and polite live region
    assert 'id="knowledge-graph-description"' in html
    assert 'id="graph-live-status"' in html
    assert 'aria-live="polite"' in html

    # Single-pointer pan and zoom controls alongside Reset View
    for btn_id in (
        "graph-pan-left-btn",
        "graph-pan-up-btn",
        "graph-pan-down-btn",
        "graph-pan-right-btn",
        "graph-zoom-in-btn",
        "graph-zoom-out-btn",
        "graph-reset-view-btn",
    ):
        assert f'id="{btn_id}"' in html, f"Missing toolbar button #{btn_id}"

    # Semantic table markup
    assert 'id="knowledge-graph-table"' in html
    assert 'id="knowledge-graph-table-body"' in html
    assert "<caption" in html
    assert '<th scope="col"' in html


def test_knowledge_graph_playwright_accessibility_interactions():
    pw_python = _find_playwright_python()
    if not pw_python:
        pytest.skip("Playwright is not available in this environment")

    port = _find_free_port()
    config = uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error")
    server = uvicorn.Server(config)
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()

    # Wait for server to bind
    deadline = time.time() + 10.0
    while time.time() < deadline:
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.2):
                break
        except OSError:
            time.sleep(0.1)
    else:
        server.should_exit = True
        pytest.fail("Timed out waiting for local FastAPI server to start")

    script = f"""
import json
from playwright.sync_api import sync_playwright

url = "http://127.0.0.1:{port}/"
errors = []

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, args=["--no-sandbox"])
    page = browser.new_page(viewport={{"width": 1280, "height": 800}})
    page.on("pageerror", lambda err: errors.append(str(err)))

    # Stub external CDN scripts so the test runs fast and deterministically offline
    def handle_route(route):
        req_url = route.request.url
        if "127.0.0.1" in req_url:
            route.continue_()
        elif "tailwindcss" in req_url:
            route.fulfill(status=200, content_type="application/javascript", body="window.tailwind = {{}};")
        elif "lucide" in req_url:
            route.fulfill(status=200, content_type="application/javascript", body="window.lucide = {{ createIcons: () => {{}} }};")
        else:
            route.fulfill(status=200, content_type="application/javascript", body="")

    page.route("**/*", handle_route)

    page.goto(url, wait_until="domcontentloaded")
    page.click("#tab-graph-btn")
    page.wait_for_function("() => typeof graphData !== 'undefined' && graphData.nodes && graphData.nodes.length > 0")

    # 1. Verify dynamic aria-label on load and layout change
    initial_label = page.get_attribute("#knowledge-graph-canvas", "aria-label")
    assert "Force-Directed Topology" in initial_label, f"Unexpected aria-label: {{initial_label}}"
    assert "nodes" in initial_label and "links" in initial_label, f"Missing counts in aria-label: {{initial_label}}"

    page.select_option("#graph-layout-mode", "funnel")
    funnel_label = page.get_attribute("#knowledge-graph-canvas", "aria-label")
    assert "Discovery Funnel" in funnel_label, f"Expected Discovery Funnel in aria-label: {{funnel_label}}"
    live_text = page.text_content("#graph-live-status").strip()
    assert "Discovery Funnel" in live_text, f"Expected layout announcement, got: {{live_text}}"
    page.select_option("#graph-layout-mode", "force")

    # 2. Single-pointer button panning
    page.click("#graph-reset-view-btn")
    cam0 = page.evaluate("() => ({{...graphCamera}})")
    assert cam0["x"] == 0 and cam0["y"] == 0 and cam0["zoom"] == 1

    page.click("#graph-pan-left-btn")
    cam_left = page.evaluate("() => ({{...graphCamera}})")
    assert cam_left["x"] > cam0["x"], f"Expected pan left to increase camera x: {{cam_left}}"
    assert "Panned" in page.text_content("#graph-live-status")

    page.click("#graph-pan-right-btn")
    cam_right = page.evaluate("() => ({{...graphCamera}})")
    assert cam_right["x"] == cam0["x"], f"Expected pan right to return camera x to 0: {{cam_right}}"

    page.click("#graph-pan-up-btn")
    cam_up = page.evaluate("() => ({{...graphCamera}})")
    assert cam_up["y"] > cam0["y"], f"Expected pan up to increase camera y: {{cam_up}}"

    page.click("#graph-pan-down-btn")
    cam_down = page.evaluate("() => ({{...graphCamera}})")
    assert cam_down["y"] == cam0["y"], f"Expected pan down to return camera y to 0: {{cam_down}}"

    # 3. Single-pointer button zooming & clamping [0.3, 3.0]
    page.click("#graph-zoom-in-btn")
    cam_zin = page.evaluate("() => ({{...graphCamera}})")
    assert cam_zin["zoom"] > 1.0, f"Expected zoom > 1.0: {{cam_zin}}"
    assert "Zoom set to" in page.text_content("#graph-live-status")

    for _ in range(15):
        page.click("#graph-zoom-in-btn")
    cam_zmax = page.evaluate("() => ({{...graphCamera}})")
    assert abs(cam_zmax["zoom"] - 3.0) < 1e-6, f"Expected max zoom clamp 3.0: {{cam_zmax}}"

    for _ in range(30):
        page.click("#graph-zoom-out-btn")
    cam_zmin = page.evaluate("() => ({{...graphCamera}})")
    assert abs(cam_zmin["zoom"] - 0.3) < 1e-6, f"Expected min zoom clamp 0.3: {{cam_zmin}}"

    page.click("#graph-reset-view-btn")
    cam_reset = page.evaluate("() => ({{...graphCamera}})")
    assert cam_reset["x"] == 0 and cam_reset["y"] == 0 and cam_reset["zoom"] == 1
    assert "reset" in page.text_content("#graph-live-status").lower()

    # 4. Keyboard navigation while canvas holds focus
    canvas = page.locator("#knowledge-graph-canvas")
    canvas.focus()

    # Arrow keys pan and prevent default scroll while canvas is focused
    prevented = page.evaluate('''() => {{
        const c = document.getElementById('knowledge-graph-canvas');
        c.focus();
        const ev = new KeyboardEvent('keydown', {{ key: 'ArrowLeft', cancelable: true, bubbles: true }});
        c.dispatchEvent(ev);
        return ev.defaultPrevented;
    }}''')
    assert prevented is True, "Expected ArrowLeft on focused canvas to call preventDefault()"
    assert page.evaluate("() => graphCamera.x") > 0

    page.keyboard.press("ArrowRight")
    assert page.evaluate("() => graphCamera.x") == 0

    page.keyboard.press("ArrowUp")
    assert page.evaluate("() => graphCamera.y") > 0

    page.keyboard.press("ArrowDown")
    assert page.evaluate("() => graphCamera.y") == 0

    # + / - zoom and 0 reset
    page.keyboard.press("+")
    assert page.evaluate("() => graphCamera.zoom") > 1.0
    page.keyboard.press("-")
    assert abs(page.evaluate("() => graphCamera.zoom") - 1.0) < 1e-6
    page.keyboard.press("+")
    page.keyboard.press("0")
    assert page.evaluate("() => graphCamera.zoom") == 1.0

    # ] and [ cycle selectedGraphNode and update aria-current + live status
    page.keyboard.press("]")
    first_selected = page.evaluate("() => selectedGraphNode ? selectedGraphNode.id : null")
    assert first_selected is not None
    assert "Selected node 1 of" in page.text_content("#graph-live-status")
    assert page.get_attribute(f'tr[data-node-id="{{first_selected}}"]', "aria-current") == "true"

    page.keyboard.press("]")
    second_selected = page.evaluate("() => selectedGraphNode ? selectedGraphNode.id : null")
    assert second_selected != first_selected
    assert page.get_attribute(f'tr[data-node-id="{{second_selected}}"]', "aria-current") == "true"
    assert page.get_attribute(f'tr[data-node-id="{{first_selected}}"]', "aria-current") is None

    page.keyboard.press("[")
    back_selected = page.evaluate("() => selectedGraphNode ? selectedGraphNode.id : null")
    assert back_selected == first_selected

    # Enter and Space inspect the selected node
    first_label = page.evaluate("() => selectedGraphNode.label")
    page.keyboard.press("Enter")
    assert first_label in page.text_content("#node-inspector-content")
    assert "Inspecting" in page.text_content("#graph-live-status")

    page.keyboard.press("]")
    second_label = page.evaluate("() => selectedGraphNode.label")
    page.keyboard.press(" ")
    assert second_label in page.text_content("#node-inspector-content")
    assert "Inspecting" in page.text_content("#graph-live-status")

    # 5. Synchronized semantic table inspection
    node_count = page.evaluate("() => graphData.nodes.length")
    row_count = page.locator("#knowledge-graph-table-body tr[data-node-id]").count()
    assert row_count == node_count, f"Expected {{node_count}} table rows, got {{row_count}}"

    # Verify linked neighbors appear in the first row (Objective links to clusters)
    first_row_text = page.locator("#knowledge-graph-table-body tr[data-node-id]").first.text_content()
    assert "Architectural Foundations" in first_row_text, f"Expected linked neighbors in row: {{first_row_text}}"

    # Click native Inspect button on the last row
    last_node = page.evaluate("() => graphData.nodes[graphData.nodes.length - 1]")
    page.click(f'button[data-inspect-node-id="{{last_node["id"]}}"]')
    assert page.evaluate("() => selectedGraphNode.id") == last_node["id"]
    assert page.get_attribute(f'tr[data-node-id="{{last_node["id"]}}"]', "aria-current") == "true"
    assert last_node["label"] in page.text_content("#node-inspector-content")
    assert "Inspecting" in page.text_content("#graph-live-status")

    # 6. Empty graph edge case
    page.evaluate('''() => {{
        graphData = {{ nodes: [], links: [] }};
        selectedGraphNode = null;
        renderAccessibleGraphTable();
        updateGraphCanvasAriaLabel();
    }}''')
    empty_text = page.text_content("#knowledge-graph-table-body").strip()
    assert "No graph nodes available" in empty_text, f"Unexpected empty table text: {{empty_text}}"
    canvas.focus()
    page.keyboard.press("]")
    assert "No graph nodes available" in page.text_content("#graph-live-status")
    page.keyboard.press("Enter")
    assert "No graph nodes available" in page.text_content("#graph-live-status")

    browser.close()

assert not errors, f"Uncaught page errors: {{errors}}"
print("PLAYWRIGHT_ACCESSIBILITY_OK")
"""

    try:
        proc = subprocess.run(
            [pw_python, "-c", script],
            capture_output=True,
            text=True,
            timeout=60,
        )
        assert proc.returncode == 0, (
            f"Playwright accessibility test failed (exit {proc.returncode}):\n"
            f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
        )
        assert "PLAYWRIGHT_ACCESSIBILITY_OK" in proc.stdout
    finally:
        server.should_exit = True
        thread.join(timeout=5)
