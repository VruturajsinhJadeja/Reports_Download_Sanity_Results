#!/bin/zsh
# Master script: Run all tests, generate HTML report, and publish to GitHub Pages
# Usage: ./run_and_publish.sh

set -e  # Exit on error

# Move to repo root
cd "$(dirname "$0")"

# Step 1: Run all reports (UAT example)
echo "[1/3] Running all reports..."
ENV_TYPE=uat python3 scripts/reports_py/cli.py --all --config scripts/reports_py/config/report_tasks.json --lob daburuat

# Step 2: Generate HTML report
echo "[2/3] Generating HTML report..."
python3 scripts/reports_py/generate_html_report.py

# Step 3: Publish HTML report to GitHub Pages
echo "[3/3] Publishing report to GitHub Pages..."
cp scripts/reports_py/report_results.html report_results.html
git add report_results.html
git commit -m "Update report_results.html ($(date '+%Y-%m-%d %H:%M:%S'))"
git push origin main

echo "\nYour report is available at: https://vruturajsinhjadeja.github.io/Reports_Download_Sanity_Results/report_results.html"
