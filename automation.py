"""
Automação Playwright:
- Lê "Devolução MED.csv" (colunas: nome na A, valor na B).
- Para cada linha, abre a página, remove dados sensíveis, substitui Comprador/Quantidade/Total,
  faz o scroll solicitado e salva um print em screenshots/{indice}_{nome}.png.
"""

from __future__ import annotations

import csv
import re
from pathlib import Path

from playwright.sync_api import Page, sync_playwright

URL = "https://jvpremiacoes.com.br/compra/681e95e057742aebcc9f4858"
CSV_FILENAME = "Devolução MED.csv"
SCREENSHOTS_DIR = Path("screenshots")


def parse_valor(raw: str) -> float:
    cleaned = re.sub(r"[^\d,.-]", "", raw.strip())
    cleaned = cleaned.replace(".", "").replace(",", ".")
    return float(cleaned)


def format_number_br(value: float, decimals: int = 3) -> str:
    formatted = f"{value:,.{decimals}f}"
    return formatted.replace(",", "X").replace(".", ",").replace("X", ".")


def format_currency_br(value: float) -> str:
    return f"R$ {format_number_br(value, decimals=2)}"


def sanitize_filename(text: str) -> str:
    safe = re.sub(r"[^A-Za-z0-9_-]+", "_", text.strip())
    return safe.strip("_") or "sem_nome"


def read_rows(csv_path: Path) -> list[tuple[str, float, float]]:
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        sample = f.read(2048)
        f.seek(0)
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=";,")
        except csv.Error:
            dialect = csv.excel

        reader = csv.reader(f, dialect)
        rows = []
        for row in reader:
            if len(row) < 2:
                continue

            name, raw_value = row[0].strip(), row[1].strip()
            if not name or not raw_value:
                continue

            try:
                value = parse_valor(raw_value)
            except ValueError:
                if reader.line_num == 1:
                    continue
                raise

            quantity = value * 0.02
            rows.append((name, value, quantity))
    return rows


def remove_sensitive_blocks(page: Page) -> None:
    labels = ["Telefone", "Data/horário", "CPF"]
    for label in labels:
        locator = page.locator(
            "div.MuiTypography-root.MuiTypography-body1.css-1dnzuhc"
            f":has(strong:has-text('{label}'))"
        )
        locator.evaluate_all("(els) => els.forEach(el => el.remove())")


def set_label_value(page: Page, label: str, value: str) -> None:
    locator = page.locator(
        "div.MuiTypography-root.MuiTypography-body1.css-1dnzuhc"
        f":has(strong:has-text('{label}'))"
    )
    locator.evaluate_all(
        "(els, text) => els.forEach(el => {"
        "  const strong = el.querySelector('strong');"
        "  if (!strong) return;"
        "  const labelHtml = strong.outerHTML;"
        "  el.innerHTML = labelHtml + ' ' + text;"
        "})",
        value,
    )


def scroll_titles(page: Page) -> None:
    at_bottom = page.evaluate(
        "() => window.innerHeight + window.scrollY >= document.body.scrollHeight"
    )
    if at_bottom:
        page.evaluate("() => window.scrollTo(0, 0)")
        return

    container = page.locator(".infinite-scroll-component__outerdiv").first
    if container.count() > 0:
        container.evaluate(
            "(el) => el.scrollBy({ top: el.clientHeight || window.innerHeight, behavior: 'instant' })"
        )


def run_automation(rows: list[tuple[str, float, float]]) -> None:
    SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()

        for idx, (name, total_value, quantity) in enumerate(rows, start=1):
            page.goto(URL, wait_until="networkidle")

            remove_sensitive_blocks(page)
            set_label_value(page, "Comprador:", name)
            set_label_value(page, "Quantidade:", format_number_br(quantity, decimals=3))
            set_label_value(page, "Total:", format_currency_br(total_value))

            scroll_titles(page)

            screenshot_name = f"{idx:03d}_{sanitize_filename(name)}.png"
            screenshot_path = SCREENSHOTS_DIR / screenshot_name
            page.screenshot(path=str(screenshot_path), full_page=False)

        browser.close()


def main() -> None:
    csv_path = Path(CSV_FILENAME)
    if not csv_path.exists():
        print(f'Arquivo "{CSV_FILENAME}" não encontrado no diretório atual.')
        return

    rows = read_rows(csv_path)
    if not rows:
        print(f'Nenhuma linha válida encontrada em "{CSV_FILENAME}".')
        return

    run_automation(rows)


if __name__ == "__main__":
    main()
