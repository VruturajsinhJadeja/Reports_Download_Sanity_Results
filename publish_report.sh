#!/bin/zsh
# Script to publish report_results.html to GitHub Pages (main branch, root)
# Usage: ./publish_report.sh

# Move to repo root (if not already there)
cd "$(dirname "$0")/../.."

REPORT_PATH="scripts/reports_py/report_results.html"
DEST_PATH="report_results.html"
REPO_URL="https://github.com/VruturajsinhJadeja/Reports_Download_Sanity_Results.git"
BRANCH="main"

# Copy the HTML report to the root
cp "$REPORT_PATH" "$DEST_PATH"

git add "$DEST_PATH"
git commit -m "Update report_results.html ($(date '+%Y-%m-%d %H:%M:%S'))"
git push origin $BRANCH

# Print the GitHub Pages link (replace USERNAME and REPO as needed)
echo "Your report is available at: https://vruturajsinhjadeja.github.io/Reports_Download_Sanity_Results/report_results.html"
