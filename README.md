# ICD-10 Coding Assistant

Tech: **Python (Flask)** + **HTML/CSS/JavaScript**. 
learn the flow: suggest → validate → bill.

## 1) How to run (Windows)

```bash
cd backend
python -m venv .venv
# activate
# Windows PowerShell:
. .venv\Scripts\Activate.ps1

pip install -r requirements.txt
python app.py
```
Now open your browser at **http://localhost:8000**

## 2) What to try

- Paste: `68-year-old with cough, fever, chest infection → suspected pneumonia.`
  - Click **Suggest Codes**, then **Validate**, then **Generate Billing**.
- Paste: `Patient with long-standing type 2 diabetes and retinopathy.`
  - Notice the combo suggestion for diabetic retinopathy.
- Paste: `Hip fracture after a fall at home.`
  - Suggests `S72.0` and prompts for external cause in validation.
- Paste: `Normal vaginal delivery.` with **Age=30**, **Sex=F**.


## 3) How the suggestion works

- Tokenizes your note into words.
- Scores each toy ICD-10 code by how many words match its title/synonyms.
- Returns the top 5 with a rough confidence.
- Adds some basic hints (fracture → S-codes, pregnancy/delivery → O-codes).

## 4) Validation rules (eg)

- **Age/Sex rule** for `O80` (only F, ages ~12–55).
- **Excludes1** example: `I10` not with `I11/I12/I13/I15`.
- **External cause prompt** when S-codes present (injuries).

## 5) Billing 

- Maps ICD-10 codes to a few fake billing items.
- Sums the prices.
