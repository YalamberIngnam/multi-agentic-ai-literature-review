"""Playwright + axe-core regression checks for HTML form labels and fieldsets."""

from __future__ import annotations

import json
import mimetypes
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, List

from jinja2 import Environment, FileSystemLoader
import pytest
from axe_playwright_python.sync_playwright import Axe
from playwright.sync_api import Page, sync_playwright

REPO_ROOT = Path(__file__).resolve().parent.parent
WEB_DIR = REPO_ROOT / "web"
TEMPLATES_DIR = WEB_DIR / "templates"
STATIC_DIR = WEB_DIR / "static"
JINJA_ENV = Environment(loader=FileSystemLoader(str(TEMPLATES_DIR)))

AXE_LABEL_OPTIONS = {
    "runOnly": {
        "type": "rule",
        "values": ["label", "select-name"],
    }
}


class _MockWebState:
    def __init__(self) -> None:
        self.start_payloads: List[Dict[str, Any]] = []
        self.settings_payloads: List[Dict[str, Any]] = []
        self.config: Dict[str, Any] = {
            "llm_provider": "nvidia",
            "has_active_key": True,
            "has_nvidia_key": True,
            "has_deepseek_key": False,
            "has_gemini_key": False,
            "active_model": "deepseek-ai/deepseek-v4-pro-0813",
            "nvidia_model": "deepseek-ai/deepseek-v4-pro-0813",
            "deepseek_model": "deepseek-reasoner",
            "pro_model": "gemini-2.5-pro",
            "flash_model": "gemini-2.5-flash",
            "app_name": "AI Co-Scientist",
            "version": "1.0.0",
        }


def _make_handler(state: _MockWebState):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
            return

        def _send_json(self, payload: Dict[str, Any], status: int = 200) -> None:
            body = json.dumps(payload).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:  # noqa: N802
            path = self.path.split("?", 1)[0]
            if path == "/":
                body = JINJA_ENV.get_template("index.html").render().encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return

            if path.startswith("/static/"):
                rel = path.removeprefix("/static/")
                file_path = (STATIC_DIR / rel).resolve()
                if STATIC_DIR.resolve() in file_path.parents and file_path.is_file():
                    mime, _ = mimetypes.guess_type(str(file_path))
                    body = file_path.read_bytes()
                    self.send_response(200)
                    self.send_header("Content-Type", mime or "application/octet-stream")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                    return

            if path == "/api/config":
                self._send_json(state.config)
                return

            if path == "/api/reports":
                self._send_json({"reports": []})
                return

            if path.startswith("/api/session/") and path.endswith("/stream"):
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.end_headers()
                self.wfile.write(b": connected\n\n")
                return

            self.send_response(404)
            self.end_headers()

        def do_POST(self) -> None:  # noqa: N802
            path = self.path.split("?", 1)[0]
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length) if length > 0 else b"{}"
            payload = json.loads(raw.decode("utf-8"))

            if path == "/api/session/start":
                state.start_payloads.append(payload)
                self._send_json({"session_id": "test-session-1", "status": "started"})
                return

            if path == "/api/config/settings":
                state.settings_payloads.append(payload)
                if payload.get("llm_provider"):
                    state.config["llm_provider"] = payload["llm_provider"]
                if payload.get("nvidia_model"):
                    state.config["nvidia_model"] = payload["nvidia_model"]
                if payload.get("deepseek_model"):
                    state.config["deepseek_model"] = payload["deepseek_model"]
                self._send_json(
                    {
                        "status": "success",
                        "message": "Settings updated!",
                        "config": state.config,
                    }
                )
                return

            self._send_json({"status": "ok"})

    return Handler


@pytest.fixture(scope="module")
def app_server():
    state = _MockWebState()
    server = ThreadingHTTPServer(("127.0.0.1", 0), _make_handler(state))
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{port}", state
    server.shutdown()
    server.server_close()


@pytest.fixture()
def browser_page(app_server):
    base_url, _ = app_server
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=["--no-sandbox"])
        context = browser.new_context(viewport={"width": 1280, "height": 900})
        page = context.new_page()
        page.on("dialog", lambda dialog: dialog.accept())
        page.goto(base_url, wait_until="networkidle")
        yield page
        context.close()
        browser.close()


def _assert_no_axe_label_violations(page: Page, view_name: str) -> None:
    results = Axe().run(page, options=AXE_LABEL_OPTIONS)
    violations = results.response.get("violations", [])
    assert not violations, (
        f"axe-core reported {len(violations)} violation(s) in {view_name}: "
        + json.dumps(violations, indent=2)
    )


def _render_mock_literature(page: Page) -> None:
    page.evaluate(
        """() => {
            literatureReviewData = {
                topic: 'State Space Models for Non-Stationary Regimes',
                executive_synthesis: 'Mock synthesis summary',
                state_of_the_art_landscape: 'Mock SOTA landscape',
                critical_knowledge_gaps: ['Gap 1'],
                search_keywords_used: ['state space model'],
                reviewed_papers: [
                    {
                        title: 'Continuous State Space Models for Time Series',
                        authors: 'Jane Doe et al.',
                        year: 2025,
                        journal_or_venue: 'NeurIPS',
                        citation_count: 42,
                        key_findings: 'Demonstrates strong non-stationary regime adaptation.',
                        doi: '10.1000/mock.2025.001',
                        url: 'https://example.com/paper-1',
                        is_recent: true,
                        source: 'arXiv'
                    }
                ],
                deep_readings: []
            };
            renderLiteratureReview();
        }"""
    )


def test_axe_label_and_select_name_across_all_views(browser_page: Page) -> None:
    page = browser_page

    # 1. Default view (#research-form)
    _assert_no_axe_label_violations(page, "default #research-form")

    # 2. Expanded advanced options
    page.locator("#research-form details summary").click()
    assert page.locator("#research-form details").get_attribute("open") is not None
    _assert_no_axe_label_violations(page, "expanded advanced options")

    # 3. Workspace tabs (#tab-explorer, #tab-matrix, #tab-literature + dynamic filter, #tab-graph)
    for tab_name in ("explorer", "matrix", "literature", "graph"):
        page.evaluate(f"switchTab('{tab_name}')")
        if tab_name == "literature":
            _render_mock_literature(page)
            page.locator("#lit-paper-filter-input").wait_for(state="visible")
        _assert_no_axe_label_violations(page, f"#tab-{tab_name}")

    # 4. #telemetry-drawer
    page.evaluate("toggleTelemetryDrawer(true)")
    page.locator("#telemetry-drawer.open").wait_for(state="visible")
    _assert_no_axe_label_violations(page, "#telemetry-drawer")
    page.evaluate("toggleTelemetryDrawer(false)")

    # 5. #settings-modal across all three providers
    page.evaluate("openSettingsModal()")
    page.locator("#settings-modal").wait_for(state="visible")
    for radio_id in (
        "provider-radio-nvidia",
        "provider-radio-deepseek",
        "provider-radio-gemini",
    ):
        page.locator(f"#{radio_id}").check()
        _assert_no_axe_label_violations(page, f"#settings-modal ({radio_id})")
    page.evaluate("closeSettingsModal()")

    # 6. #steer-modal
    page.evaluate("openSteerModal()")
    page.locator("#steer-modal").wait_for(state="visible")
    _assert_no_axe_label_violations(page, "#steer-modal")
    page.evaluate("closeSteerModal()")


def test_all_form_controls_have_programmatic_labels_and_semantics(
    browser_page: Page,
) -> None:
    page = browser_page
    page.evaluate("switchTab('literature')")
    _render_mock_literature(page)

    # Every <input>, <select>, and <textarea> must have an explicit label with text
    unlabeled = page.evaluate(
        """() => {
            const controls = Array.from(document.querySelectorAll('input, select, textarea'));
            const missing = [];
            for (const el of controls) {
                const labels = Array.from(el.labels || []);
                const text = labels.map(l => (l.textContent || '').trim()).join(' ').trim();
                if (labels.length === 0 || !text) {
                    missing.push({
                        tag: el.tagName.toLowerCase(),
                        id: el.id || null,
                        name: el.name || null
                    });
                }
            }
            return { total: controls.length, missing };
        }"""
    )
    assert unlabeled["total"] == 28
    assert unlabeled["missing"] == [], f"Controls missing labels: {unlabeled['missing']}"

    # Helper text linked via aria-describedby on #search-keywords
    described_by = page.locator("#search-keywords").get_attribute("aria-describedby")
    assert described_by == "search-keywords-help"
    help_text = page.locator("#search-keywords-help").text_content() or ""
    assert "Comma-separated terms" in help_text

    # #settings-modal provider radios use <fieldset> and <legend> with no orphaned <label>
    fieldset_info = page.evaluate(
        """() => {
            const modal = document.getElementById('settings-modal');
            const fieldset = modal.querySelector('fieldset');
            const legend = fieldset ? fieldset.querySelector('legend') : null;
            const radioIds = fieldset
                ? Array.from(fieldset.querySelectorAll('input[type="radio"]')).map(r => r.id)
                : [];
            const orphanedLabels = Array.from(modal.querySelectorAll('label')).filter(
                l => !l.control
            ).map(l => l.textContent.trim());
            return {
                hasFieldset: Boolean(fieldset),
                legendText: legend ? legend.textContent.trim() : null,
                radioIds,
                orphanedLabels
            };
        }"""
    )
    assert fieldset_info["hasFieldset"] is True
    assert fieldset_info["legendText"] == "Active LLM Provider"
    assert fieldset_info["radioIds"] == [
        "provider-radio-nvidia",
        "provider-radio-deepseek",
        "provider-radio-gemini",
    ]
    assert fieldset_info["orphanedLabels"] == []


def test_clicking_visible_labels_focuses_associated_controls(
    browser_page: Page,
) -> None:
    page = browser_page

    # Main #research-form visible labels
    for control_id in (
        "domain-select",
        "goal-title",
        "problem-statement",
        "search-keywords",
    ):
        page.locator(f'label[for="{control_id}"]').click()
        assert page.evaluate("document.activeElement.id") == control_id

    # Expanded advanced options visible labels
    page.locator("#research-form details summary").click()
    for control_id in (
        "specific-constraints",
        "available-resources",
        "num-papers",
        "num-hypotheses",
        "tournament-rounds",
        "steerable-mode",
    ):
        page.locator(f'label[for="{control_id}"]').click()
        assert page.evaluate("document.activeElement.id") == control_id

    # #settings-modal visible labels across providers
    page.evaluate("openSettingsModal()")
    page.locator("#settings-modal").wait_for(state="visible")
    for radio_id, field_ids in (
        ("provider-radio-nvidia", ("modal-nvidia-key", "modal-nvidia-model")),
        ("provider-radio-deepseek", ("modal-deepseek-key", "modal-deepseek-model")),
        ("provider-radio-gemini", ("modal-gemini-key",)),
    ):
        page.locator(f'label[for="{radio_id}"]').click()
        assert page.locator(f"#{radio_id}").is_checked()
        for field_id in field_ids:
            page.locator(f'label[for="{field_id}"]').click()
            assert page.evaluate("document.activeElement.id") == field_id
    page.evaluate("closeSettingsModal()")

    # #steer-modal visible label
    page.evaluate("openSteerModal()")
    page.locator("#steer-modal").wait_for(state="visible")
    page.locator('label[for="steer-notes"]').click()
    assert page.evaluate("document.activeElement.id") == "steer-notes"
    page.evaluate("closeSteerModal()")


def test_existing_js_workflows_unaffected(
    browser_page: Page, app_server
) -> None:
    _, state = app_server
    page = browser_page
    state.start_payloads.clear()
    state.settings_payloads.clear()

    # 1. Preset loading
    page.evaluate("loadPreset('data_science_time_series')")
    assert page.locator("#domain-select").input_value() == "data_science_ai"
    assert page.locator("#goal-title").input_value() != ""
    assert page.locator("#problem-statement").input_value() != ""
    assert page.locator("#search-keywords").input_value() != ""

    # 2. Research form submission
    page.locator("#start-btn").click()
    page.wait_for_timeout(200)
    assert len(state.start_payloads) == 1
    submitted = state.start_payloads[0]
    assert submitted["domain"] == "data_science_ai"
    assert submitted["title"] == page.locator("#goal-title").input_value()

    # 3. Telemetry filtering
    page.evaluate(
        """() => {
            tracesList = [
                {
                    id: 't1',
                    timestamp: '10:00:00',
                    agent_name: 'LiteratureAgent',
                    action_type: 'LLM_STRUCTURED_CALL',
                    schema_name: 'LiteratureReview',
                    provider: 'nvidia',
                    model_name: 'deepseek-v4',
                    status: 'SUCCESS',
                    latency_ms: 120,
                    system_instruction: 'sys',
                    prompt: 'prompt',
                    response: '{}'
                },
                {
                    id: 't2',
                    timestamp: '10:00:01',
                    agent_name: 'TournamentAgent',
                    action_type: 'LLM_TEXT_CALL',
                    schema_name: 'Debate',
                    provider: 'nvidia',
                    model_name: 'deepseek-v4',
                    status: 'SUCCESS',
                    latency_ms: 95,
                    system_instruction: 'sys',
                    prompt: 'debate prompt',
                    response: 'winner'
                }
            ];
            toggleTelemetryDrawer(true);
            filterTraces();
        }"""
    )
    page.locator("#telemetry-filter-type").select_option("LLM_TEXT_CALL")
    list_text = page.locator("#telemetry-traces-list").text_content() or ""
    assert "TournamentAgent" in list_text
    assert "LiteratureAgent" not in list_text

    page.locator("#telemetry-filter-type").select_option("all")
    page.locator("#telemetry-search-input").fill("LiteratureAgent")
    list_text = page.locator("#telemetry-traces-list").text_content() or ""
    assert "LiteratureAgent" in list_text
    assert "TournamentAgent" not in list_text
    page.evaluate("toggleTelemetryDrawer(false)")

    # 4. Settings persistence
    page.evaluate("openSettingsModal()")
    page.locator("#provider-radio-deepseek").check()
    page.locator("#modal-deepseek-key").fill("sk-test-key-123")
    page.locator("#modal-deepseek-model").fill("deepseek-chat")
    page.locator("#settings-modal button:has-text('Save & Apply')").click()
    page.wait_for_timeout(200)
    assert len(state.settings_payloads) == 1
    saved = state.settings_payloads[0]
    assert saved["llm_provider"] == "deepseek"
    assert saved["deepseek_api_key"] == "sk-test-key-123"
    assert saved["deepseek_model"] == "deepseek-chat"
