"""Render the 2026 Annual Report PDF. Run from repo root: python3 tools/render_report.py
Needs Chromium (set CHROMIUM to its path) and the Inter font installed."""
import os
import shutil
import subprocess
import sys

sys.path.insert(0, 'tools')
import build_report

exe = os.environ.get('CHROMIUM') or next(filter(None, map(shutil.which, ('chromium', 'google-chrome', 'chrome'))), '/opt/pw-browsers/chromium')
src = '_report.html'  # at the root so relative links resolve
open(src, 'w').write(build_report.print_html())
try:
    subprocess.run([exe, '--headless', '--no-sandbox', '--disable-gpu', '--no-pdf-header-footer', '--generate-pdf-document-outline', '--export-tagged-pdf',
                    f'--print-to-pdf={build_report.PDF}', 'file://' + os.path.abspath(src)], check=True, stderr=subprocess.DEVNULL)
finally:
    os.remove(src)
print(build_report.PDF, os.path.getsize(build_report.PDF) // 1024, 'KB')
