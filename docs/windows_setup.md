# Windows setup for the researcher

## 1. Install the prerequisites

Install Python 3.12 and Git for Windows. Open a new PowerShell window after installation. [Python for Windows](https://www.python.org/downloads/windows/) · [Git for Windows](https://git-scm.com/install/windows)

Confirm that both commands work and that the Python command reports version 3.12:

```powershell
py -3.12 --version
git --version
```

## 2. Clone the project and install dependencies

Open PowerShell in the folder where you want to keep the project. The virtual environment has its own Python executable, so the commands below work without activating it.

```powershell
git clone https://github.com/patriciobgm/beyond-the-bars.git
Set-Location .\beyond-the-bars
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## 3. Run the tests and the synthetic demo

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe main.py --demo
Invoke-Item .\outputs\reports\analysis_report.html
```

Expect 11 passing tests and a report marked as synthetic.

## 4. Run the Sinio vs. Poison13 analysis

Copy the timestamped transcript supplied by the project owner into the cloned project as `data\raw\transcript.csv`. The Git repository provides the blank template. Fill in the original YouTube URL and selection reason in `config\research_settings.json` for your research records.

```powershell
.\.venv\Scripts\python.exe main.py --input .\data\raw\transcript.csv --config .\config\research_settings.json
Invoke-Item .\outputs\reports\analysis_report.html
```

Each run writes to the same `outputs` folder. Copy that folder before another run if you need to keep both sets of reports. Use the source video to review rhyme and rebuttal candidates and record your judgments in `data\validation\manual_validation.csv`.

## 5. Open the optional notebook

The notebook walks through each technique with synthetic data. Use **Shift+Enter** to run each cell.

```powershell
.\.venv\Scripts\python.exe -m notebook .\notebooks\battle_analysis.ipynb
```
