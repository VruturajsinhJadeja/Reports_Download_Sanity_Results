Setup
1) Create venv and install deps:
   python3 -m venv .venv && source .venv/bin/activate
   pip install -r requirements.txt

Usage
python cli.py \
  --base-url https://demo.salescode.ai \
  --token YOUR_TOKEN \
  --lob daburdemo \
  --report-name UserMasterReport_Dabur \
  --format xlsx \
  --user vruturajsinh.jadeja@salescode.ai \
  --timeout-ms 600000 \
  --interval-ms 3000


