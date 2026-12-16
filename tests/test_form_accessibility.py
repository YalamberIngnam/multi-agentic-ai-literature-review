"""Automated template rendering and Playwright axe-core accessibility tests for form controls."""

import socket
import threading
import time
from pathlib import Path

import pytest
import uvicorn
from bs4 import BeautifulSoup
from fastapi.testclient import TestClient
from jinja2 import Environment, FileSystemLoader, select_autoescape

from web.app import app

TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "web" / "templates"

EXPECTED_STATIC_CONTROLS = {
    # Main research form (9 macro-rendered + 1 checkbox)
    "domain-select",
    "goal-title",
    "problem-statement",
    "search-keywords",
    "specific-constraints",
    "available-resources",
    "num-papers",
    "num-hypotheses",
    "tournament-rounds",
    "steerable-mode",
    # Workspace tabs (6 macro-rendered)
    "explorer-query-input",
    "explorer-domain-select",
    "matrix-query-input",
    "matrix-domain-select",
    "paper-search-query",
    "graph-layout-mode",
    # Telemetry drawer (2 macro-rendered)
    "telemetry-search-input",
    "telemetry-filter-type",
    # Settings modal (3 radios + 5 inputs)
    "provider-radio-nvidia",
    "provider-radio-deepseek",
    "provider-radio-gemini",
    "modal-nvidia-key",
    "modal-nvidia-model",
    "modal-deepseek-key",
    "modal-deepseek-model",
    "modal-gemini-key",
    # Steer modal (1 textarea)
    "steer-notes",
}


def _render_index_soup() -> BeautifulSoup:
    client = TestClient(app)
    resp = client.get("/")
    assert resp.status_code == 200
    return BeautifulSoup(resp.text, "html.parser")


def test_index_renders_all_controls_with_explicit_labels():
    """Every static form control in index.html must have a programmatic <label for=...>."""
    soup = _render_index_soup()
    controls = soup.find_all(["input", "select", "textarea"])
    rendered_ids = {c.get("id") for c in controls}

    assert rendered_ids == EXPECTED_STATIC_CONTROLS
    assert len(controls) == 27

    for control in controls:
        cid = control.get("id")
        assert cid, f"Form control missing id: {control}"
        label = soup.find("label", attrs={"for": cid})
        assert label is not None, f"Control #{cid} has no matching <label for='{cid}'>"
        assert label.get_text(strip=True), f"Label for #{cid} has empty text"


def test_index_preserves_attributes_handlers_aria_and_fieldset():
    """Verify preserved DOM attributes, inline JS handlers, aria-describedby, and fieldset/legend."""
    soup = _render_index_soup()

    # Required attributes & constraints
    assert soup.find(id="goal-title").has_attr("required")
    assert soup.find(id="problem-statement").has_attr("required")

    num_hyp = soup.find(id="num-hypotheses")
    assert num_hyp["type"] == "number"
    assert num_hyp["min"] == "3"
    assert num_hyp["max"] == "10"
    assert num_hyp["value"] == "5"

    rounds = soup.find(id="tournament-rounds")
    assert rounds["type"] == "number"
    assert rounds["min"] == "2"
    assert rounds["max"] == "8"
    assert rounds["value"] == "4"

    # WCAG ARIA1 help text association on #search-keywords
    keywords = soup.find(id="search-keywords")
    described_by = keywords.get("aria-describedby")
    assert described_by == "search-keywords-help"
    help_el = soup.find(id=described_by)
    assert help_el is not None
    assert "Comma-separated terms" in help_el.get_text(strip=True)

    # Preserved inline JS handlers
    assert soup.find(id="graph-layout-mode").get("onchange") == "renderKnowledgeGraph()"
    assert soup.find(id="telemetry-search-input").get("oninput") == "filterTraces()"
    assert soup.find(id="telemetry-filter-type").get("onchange") == "filterTraces()"

    # Password inputs & default values in settings modal
    assert soup.find(id="modal-nvidia-key")["type"] == "password"
    assert soup.find(id="modal-deepseek-key")["type"] == "password"
    assert soup.find(id="modal-gemini-key")["type"] == "password"
    assert soup.find(id="modal-nvidia-model")["value"] == "deepseek-ai/deepseek-v4-pro-0813"
    assert soup.find(id="modal-deepseek-model")["value"] == "deepseek-reasoner"

    # WCAG H71 fieldset + legend for LLM provider radio group
    fieldset = soup.find("fieldset", id="llm-provider-group")
    assert fieldset is not None
    legend = fieldset.find("legend")
    assert legend is not None
    assert legend.get_text(strip=True) == "Active LLM Provider"

    radios = fieldset.find_all("input", attrs={"type": "radio", "name": "llm-provider-choice"})
    assert {r["id"] for r in radios} == {
        "provider-radio-nvidia",
        "provider-radio-deepseek",
        "provider-radio-gemini",
    }
    for radio in radios:
        assert radio.get("onchange") == "toggleProviderInputs()"

    # Visually hidden labels on compact toolbar controls
    sr_only_ids = [
        "explorer-query-input",
        "explorer-domain-select",
        "matrix-query-input",
        "matrix-domain-select",
        "paper-search-query",
        "graph-layout-mode",
        "telemetry-search-input",
        "telemetry-filter-type",
    ]
    for cid in sr_only_ids:
        label = soup.find("label", attrs={"for": cid})
        assert label is not None
        assert "sr-only" in (label.get("class") or [])


def test_form_field_macros_direct_rendering():
    """Unit test each macro in partials/form_fields.html directly."""
    env = Environment(
        loader=FileSystemLoader(str(TEMPLATES_DIR)),
        autoescape=select_autoescape(["html"]),
    )
    tpl = env.from_string(
        """
        {% from "partials/form_fields.html" import text_field, number_field, textarea_field, select_field, radio_group %}
        {% call text_field(id='t1', label='API Token', input_type='password', help_text='Keep secret') %}
          <span class="slot-marker">preset</span>
        {% endcall %}
        {{ text_field(id='t2', label='Compact Search', sr_only=True) }}
        {{ number_field(id='n1', label='Count', min=0, max=10, value=0) }}
        {{ textarea_field(id='ta1', label='Notes', rows=4, required=True) }}
        {{ select_field(id='s1', label='Mode', sr_only=True, wrap=False, options=[{'value': 'a', 'label': 'Alpha', 'selected': True}]) }}
        {{ radio_group(id='rg1', label='Choice', name='choice', options=[{'id': 'r1', 'value': '1', 'label': 'One', 'description': 'First'}]) }}
        """
    )
    soup = BeautifulSoup(tpl.render(), "html.parser")

    # text_field with caller() and help_text
    t1 = soup.find(id="t1")
    assert t1["type"] == "password"
    assert t1["aria-describedby"] == "t1-help"
    assert soup.find(id="t1-help").get_text(strip=True) == "Keep secret"
    assert soup.find("label", attrs={"for": "t1"}).get_text(strip=True) == "API Token"
    assert soup.find(class_="slot-marker") is not None

    # sr_only text_field
    assert "sr-only" in soup.find("label", attrs={"for": "t2"})["class"]

    # number_field handles falsy 0 value/min
    n1 = soup.find(id="n1")
    assert n1["min"] == "0"
    assert n1["value"] == "0"
    assert soup.find("label", attrs={"for": "n1"}).get_text(strip=True) == "Count"

    # textarea_field
    ta1 = soup.find(id="ta1")
    assert ta1.name == "textarea"
    assert ta1.has_attr("required")
    assert soup.find("label", attrs={"for": "ta1"}).get_text(strip=True) == "Notes"

    # select_field with sr_only and wrap=False
    assert "sr-only" in soup.find("label", attrs={"for": "s1"})["class"]
    assert soup.find(id="s1").find("option")["value"] == "a"

    # radio_group with fieldset + legend + explicit for
    fs = soup.find("fieldset", id="rg1")
    assert fs is not None
    assert fs.find("legend").get_text(strip=True) == "Choice"
    assert soup.find("label", attrs={"for": "r1"}) is not None


def _find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture(scope="module")
def live_server_url():
    port = _find_free_port()
    config = uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error")
    server = uvicorn.Server(config)
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()

    deadline = time.time() + 10.0
    while time.time() < deadline:
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.2):
                break
        except OSError:
            time.sleep(0.05)

    yield f"http://127.0.0.1:{port}"
    server.should_exit = True
    thread.join(timeout=5)


def _assert_no_axe_label_violations(page, view_name: str):
    from axe_playwright_python.sync_playwright import Axe

    axe = Axe()
    results = axe.run(
        page,
        options={"runOnly": {"type": "rule", "values": ["label", "select-name"]}},
    )
    violations = results.response.get("violations", [])
    assert violations == [], f"axe-core violations in {view_name}: {violations}"


def _get_ax_nodes(page) -> list[dict]:
    """Fetch full Chromium Accessibility Tree via CDP."""
    cdp = page.context.new_cdp_session(page)
    try:
        tree = cdp.send("Accessibility.getFullAXTree")
        return tree.get("nodes", [])
    finally:
        cdp.detach()


def test_playwright_axe_and_accessibility_tree_all_views(live_server_url):
    """Verify 0 axe-core label/select-name violations and valid AX names across all views."""
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1280, "height": 900})
        page = context.new_page()
        page.goto(live_server_url, wait_until="domcontentloaded")
        page.wait_for_selector("#research-form")

        # 1. Default view
        _assert_no_axe_label_violations(page, "default")

        # 2. Expanded Advanced Options accordion
        page.locator("#research-form details summary").click()
        page.wait_for_selector("#num-hypotheses", state="visible")
        _assert_no_axe_label_violations(page, "advanced-options")

        # 3. Explorer tab
        page.locator("#tab-explorer-btn").click()
        page.wait_for_selector("#explorer-query-input", state="visible")
        _assert_no_axe_label_violations(page, "tab-explorer")

        # 4. Sector & Dataset Matrix tab
        page.locator("#tab-matrix-btn").click()
        page.wait_for_selector("#matrix-query-input", state="visible")
        _assert_no_axe_label_violations(page, "tab-matrix")

        # 5. Literature Review tab (including dynamically rendered #lit-paper-filter-input)
        page.locator("#tab-literature-btn").click()
        page.wait_for_selector("#paper-search-query", state="visible")
        page.evaluate(
            """() => {
                literatureReviewData = {
                    state_of_the_art_landscape: 'Mock SOTA summary',
                    critical_knowledge_gaps: ['Gap A'],
                    search_keywords_used: ['state space'],
                    reviewed_papers: [
                        {
                            title: 'Test Paper',
                            authors: 'Doe et al.',
                            year: '2025',
                            journal_or_venue: 'NeurIPS',
                            key_findings: 'Findings',
                            relevance_to_hypothesis: 'Relevant',
                            is_recent: true,
                            citation_count: 42
                        }
                    ]
                };
                renderLiteratureReview();
            }"""
        )
        page.wait_for_selector("#lit-paper-filter-input", state="visible")
        _assert_no_axe_label_violations(page, "tab-literature-with-dynamic-filter")

        # Verify dynamic filter input has accessible name in Chromium AX tree
        lit_filter_ax = [
            n
            for n in _get_ax_nodes(page)
            if (n.get("role") or {}).get("value") == "textbox"
            and "Filter papers by title, author, or venue" in ((n.get("name") or {}).get("value") or "")
        ]
        assert len(lit_filter_ax) == 1, "Dynamic #lit-paper-filter-input missing accessible name in AX tree"

        # 6. Knowledge Graph tab
        page.locator("#tab-graph-btn").click()
        page.wait_for_selector("#graph-layout-mode", state="visible")
        _assert_no_axe_label_violations(page, "tab-graph")

        # 7. Telemetry Drawer
        page.evaluate("toggleTelemetryDrawer(true)")
        page.wait_for_selector("#telemetry-search-input", state="visible")
        _assert_no_axe_label_violations(page, "telemetry-drawer")
        page.evaluate("toggleTelemetryDrawer(false)")

        # 8. Settings Modal (verify all 3 provider views + fieldset/legend in AX tree)
        page.evaluate("openSettingsModal()")
        page.wait_for_selector("#settings-modal", state="visible")
        for radio_id in ("provider-radio-nvidia", "provider-radio-deepseek", "provider-radio-gemini"):
            page.locator(f"label[for='{radio_id}']").click()
            _assert_no_axe_label_violations(page, f"settings-modal-{radio_id}")

        # Verify radio group legend and radio accessible names in Chromium AX tree
        ax_nodes = _get_ax_nodes(page)
        group_names = [
            (n.get("name") or {}).get("value", "")
            for n in ax_nodes
            if (n.get("role") or {}).get("value") == "group"
        ]
        assert any(
            name.lower() == "active llm provider" for name in group_names
        ), f"Fieldset legend missing in AX tree groups: {group_names}"

        radio_names = [
            (n.get("name") or {}).get("value", "")
            for n in ax_nodes
            if (n.get("role") or {}).get("value") == "radio"
        ]
        assert any("NVIDIA NIM" in name for name in radio_names)
        assert any("DeepSeek" in name for name in radio_names)
        assert any("Google Gemini" in name for name in radio_names)
        page.evaluate("closeSettingsModal()")

        # 9. Steer Modal
        page.evaluate("openSteerModal()")
        page.wait_for_selector("#steer-notes", state="visible")
        _assert_no_axe_label_violations(page, "steer-modal")
        page.evaluate("closeSteerModal()")

        browser.close()
