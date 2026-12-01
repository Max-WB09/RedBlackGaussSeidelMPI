#!/usr/bin/env python3
"""Assemble report/relatorio.html (text + tables + charts + numbered code)
and print it to report/relatorio.pdf with headless Edge/Chrome.

Usage: python3 report/build.py   (run report/figures.py first)
"""

import csv
import html
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORT = ROOT / "report"
CODE_FILES = ["src/solver.h", "src/sequential.c", "src/parallel.c",
              "scripts/bench.sbatch", "scripts/series.sbatch",
              "scripts/submit_atlantica.sh", "report/ftz.c"]
TABLES = [("N = 512", ROOT / "results/slurm/n512"),
          ("N = 2048", ROOT / "results/slurm/n2048"),
          ("N = 2048 com FTZ/DAZ (diagnóstico)", ROOT / "results/ftz/n2048")]


def br(value, digits):
    return f"{value:.{digits}f}".replace(".", ",")


def sequential_seconds(directory):
    times = []
    for path in sorted(directory.rglob("seq_r*.csv")):
        with path.open(newline="") as stream:
            times.append(float(next(csv.DictReader(stream))["total_seconds"]))
    times.sort()
    return times[len(times) // 2]


def table(title, directory):
    with (directory / "summary.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    head = ("<tr><th>P</th><th>Tempo (s)</th><th>S</th><th>E</th>"
            "<th>Amdahl</th><th>Comp. (s)</th><th>Verif. média</th>"
            "<th>Verif. mín.</th><th>Espera</th><th>Troca (s)</th></tr>")
    body = [f"<tr><td>seq</td><td>{br(sequential_seconds(directory), 2)}</td>"
            "<td>1,00</td><td>1,00</td><td>1,00</td>"
            "<td colspan=5 class=muted>(sem comunicação)</td></tr>"]
    for r in rows:
        f = {k: float(v) for k, v in r.items()}
        body.append(
            f"<tr><td>{int(f['processes'])}</td><td>{br(f['seconds'], 2)}</td>"
            f"<td>{br(f['speedup'], 2)}</td><td>{br(f['efficiency'], 2)}</td>"
            f"<td>{br(f['amdahl_speedup'], 1)}</td>"
            f"<td>{br(f['compute_seconds'], 2)}</td>"
            f"<td>{br(f['verify_mean_seconds'], 3)}</td>"
            f"<td>{br(f['verify_min_seconds'], 3)}</td>"
            f"<td>{br(f['verify_wait_seconds'], 3)}</td>"
            f"<td>{br(f['exchange_seconds'], 3)}</td></tr>")
    return (f"<table><caption>{title}</caption><thead>{head}</thead>"
            f"<tbody>{''.join(body)}</tbody></table>")


def code_listing(name):
    lines = (ROOT / name).read_text(encoding="utf-8").splitlines()
    rows = "".join(f"<tr><td class=ln>{i}</td><td>{html.escape(line) or ' '}</td></tr>"
                   for i, line in enumerate(lines, 1))
    return f"<div class=file><h3>{name}</h3><table class=code>{rows}</table></div>"


def main():
    text = (REPORT / "texto.html").read_text(encoding="utf-8")
    tables = "".join(table(t, d) for t, d in TABLES)
    code = "".join(code_listing(name) for name in CODE_FILES)
    template = (REPORT / "template.html").read_text(encoding="utf-8")
    page = (template.replace("{{TEXTO}}", text).replace("{{TABELAS}}", tables)
            .replace("{{CODIGO}}", code))
    out = REPORT / "relatorio.html"
    out.write_text(page, encoding="utf-8")
    browser = next((b for b in (
        shutil.which("msedge"), shutil.which("chrome"), shutil.which("chromium"),
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
        if b and Path(b).exists()), None)
    if browser is None:
        print("No headless browser found; open report/relatorio.html and print to PDF")
        return
    subprocess.run([browser, "--headless", "--disable-gpu",
                    "--no-pdf-header-footer",
                    f"--print-to-pdf={REPORT / 'relatorio.pdf'}",
                    out.resolve().as_uri()], check=True)
    print("wrote report/relatorio.pdf")


if __name__ == "__main__":
    main()
