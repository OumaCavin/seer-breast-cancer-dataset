#!/usr/bin/env python3
"""Capture browser screenshots of every page of the Streamlit application.

The script drives a real Chromium browser against a running Streamlit server,
waits for each page's charts to finish rendering, and writes full-page PNG
screenshots. It is used by the CI pipeline to publish fresh screenshots and can
be run locally to refresh the documentation images.

Usage
-----
    python scripts/capture_screenshots.py --start-server
    python scripts/capture_screenshots.py --base-url http://localhost:8501
"""

from __future__ import annotations

import argparse
import contextlib
import os
import socket
import subprocess
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUTPUT = REPO_ROOT / "docs" / "screenshots"

PAGES = [
    ("overview", "Overview"),
    ("data_explorer", "Data Explorer"),
    ("cluster_explorer", "Cluster Explorer"),
    ("algorithm_comparison", "Algorithm Comparison"),
    ("clinical_insights", "Clinical Insights"),
    ("methodology", "Methodology"),
]

DESKTOP = {"width": 1440, "height": 900}
MOBILE = {"width": 390, "height": 844}


def port_is_open(host: str, port: int, timeout: float = 1.0) -> bool:
    """Return True when a TCP connection to the address succeeds."""
    with contextlib.closing(socket.socket(socket.AF_INET, socket.SOCK_STREAM)) as sock:
        sock.settimeout(timeout)
        return sock.connect_ex((host, port)) == 0


@contextlib.contextmanager
def streamlit_server(port: int, headless: bool = True):
    """Run a Streamlit server for the duration of the context."""
    command = [
        sys.executable,
        "-m",
        "streamlit",
        "run",
        "streamlit_app.py",
        "--server.port",
        str(port),
        "--server.headless",
        "true" if headless else "false",
        "--server.address",
        "0.0.0.0",
        "--browser.gatherUsageStats",
        "false",
    ]
    process = subprocess.Popen(
        command,
        cwd=str(REPO_ROOT),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        env={**os.environ, "STREAMLIT_BROWSER_GATHER_USAGE_STATS": "false"},
    )
    try:
        deadline = time.time() + 180
        while time.time() < deadline:
            if process.poll() is not None:
                output = process.stdout.read() if process.stdout else ""
                raise RuntimeError(f"Streamlit exited early:\n{output}")
            if port_is_open("127.0.0.1", port):
                break
            time.sleep(0.5)
        else:
            raise TimeoutError("Streamlit did not start within 180 seconds")
        yield process
    finally:
        process.terminate()
        try:
            process.wait(timeout=20)
        except subprocess.TimeoutExpired:
            process.kill()


def settle(page, timeout: int = 45000) -> None:
    """Wait until the page has rendered and no spinner is visible."""
    page.wait_for_selector('[data-testid="stAppViewContainer"]', timeout=timeout)
    page.wait_for_load_state("networkidle", timeout=timeout)
    page.wait_for_timeout(2500)
    try:
        page.wait_for_selector('[data-testid="stStatusWidget"]', state="hidden", timeout=8000)
    except Exception:
        pass
    page.wait_for_timeout(600)


def scroll_top(page) -> None:
    """Reset every scroll container so the capture starts at the page heading."""
    page.evaluate(
        """() => {
            const reset = (node) => {
                if (node && node.scrollHeight > node.clientHeight + 4) {
                    node.scrollTop = 0;
                }
            };
            reset(document.scrollingElement);
            reset(document.body);
            reset(document.querySelector('[data-testid="stMain"]'));
            reset(document.querySelector('section.main'));
            document.querySelectorAll('*').forEach(reset);
        }"""
    )
    page.mouse.wheel(0, -20000)
    page.wait_for_timeout(400)


def content_height(page) -> int:
    """Return the height of the rendered app content.

    The measurement uses the lowest edge of the real content rather than the
    scroll container height, because the sidebar and the footer keep the
    container taller than the page body.
    """
    measured = page.evaluate(
        """() => {
            const container =
                document.querySelector('[data-testid="stMainBlockContainer"]') ||
                document.querySelector('.block-container');
            if (container) {
                const height = Math.max(container.scrollHeight, container.offsetHeight);
                if (height > 0) {
                    return height;
                }
            }
            const main = document.querySelector('[data-testid="stMain"]');
            return main ? main.scrollHeight : 900;
        }"""
    )
    try:
        return int(measured)
    except (TypeError, ValueError):
        return DESKTOP["height"]


def fit_viewport(page, width: int, max_height: int = 6800) -> None:
    """Grow the viewport so the whole scrollable page fits in the capture.

    Streamlit renders inside its own scroll container, so a full-page
    screenshot only captures the viewport. Measuring the container and
    resizing the viewport is what produces a complete image.
    """
    scroll_top(page)
    for _ in range(3):
        measured = content_height(page) + 60
        height = max(DESKTOP["height"], min(measured, max_height))
        page.set_viewport_size({"width": width, "height": height})
        page.wait_for_timeout(1400)
        scroll_top(page)
        if content_height(page) + 60 <= height:
            break
    page.wait_for_timeout(600)


def open_page(page, base_url: str, title: str, width: int = DESKTOP["width"]) -> None:
    """Navigate to a page through the sidebar navigation."""
    page.goto(base_url, wait_until="domcontentloaded", timeout=60000)
    settle(page)
    if title != "Overview":
        link = page.locator(
            '[data-testid="stSidebarNav"] a, [data-testid="stSidebar"] a',
            has_text=title,
        )
        if link.count() == 0:
            link = page.get_by_role("link", name=title)
        link.first.click()
        page.wait_for_timeout(1200)
        settle(page)
    fit_viewport(page, width)


def capture(base_url: str, output_dir: Path, only: list[str] | None = None) -> list[Path]:
    """Capture a screenshot for every page and return the written paths."""
    from playwright.sync_api import sync_playwright

    output_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(args=["--no-sandbox"])
        context = browser.new_context(viewport=DESKTOP, device_scale_factor=2)
        page = context.new_page()

        for slug, title in PAGES:
            if only and slug not in only:
                continue
            print(f"[capture] {title}", flush=True)
            open_page(page, base_url, title)
            target = output_dir / f"{slug}.png"
            page.screenshot(path=str(target))
            written.append(target)
            print(f"[capture] wrote {target}", flush=True)

        if not only:
            print("[capture] mobile overview", flush=True)
            open_page(page, base_url, "Overview", width=MOBILE["width"])
            target = output_dir / "overview_mobile.png"
            page.screenshot(path=str(target))
            written.append(target)
            print(f"[capture] wrote {target}", flush=True)

        context.close()
        browser.close()

    return written


def main() -> int:
    """Parse arguments, optionally start the server, and capture screenshots."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default="http://127.0.0.1:8501")
    parser.add_argument("--port", type=int, default=8501)
    parser.add_argument("--output-dir", default=str(DEFAULT_OUTPUT))
    parser.add_argument("--start-server", action="store_true")
    parser.add_argument("--only", nargs="*", default=None)
    args = parser.parse_args()

    output_dir = Path(args.output_dir).resolve()

    if args.start_server:
        with streamlit_server(args.port):
            capture(args.base_url, output_dir, args.only)
    else:
        if not port_is_open("127.0.0.1", args.port):
            print(
                f"No server on port {args.port}. Start one or pass --start-server.",
                file=sys.stderr,
            )
            return 1
        capture(args.base_url, output_dir, args.only)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
