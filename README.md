# GPAT Medicinal Chemistry Concepts — Starter App

## Run on your computer
1. Install Python 3.10+ from python.org (tick "Add to PATH").
2. Open a terminal in this folder and run:
   ```
   pip install -r requirements.txt
   streamlit run app.py
   ```
3. The app opens in your browser. Create an account, then sign in.

## Add content (no coding needed)
Open the files in `data/` with Excel and add rows. Save as CSV.
- `concepts.csv` — one row per drug: mechanism, SAR points, uses, adverse effects, GPAT tip.
  Separate multiple points with a semicolon (;). Do not use commas inside a cell.
- `mcqs.csv` — question, options A–D, answer letter, explanation.
- `viva.csv` — question and answer.

## Put it online (free)
1. Create a GitHub account and upload this whole folder as a new repository.
2. Go to share.streamlit.io, sign in with GitHub, choose the repository and `app.py`, click Deploy.
3. You get a public link to share with students.

## Before a real public launch
The built-in login saves accounts in a file, which Streamlit Cloud wipes on restart.
Switch to Firebase or Supabase authentication for permanent student accounts.
