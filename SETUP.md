# Setup Instructions

## 1. Prerequisites
- Windows
- Python 3.x
- Visual Studio Code (recommended)

## 2. Verify Python Installation

Open PowerShell and run:

```powershell
python --version
```

If Python is installed, its version will be displayed.

## 3. Open the Project

Open the `track2_decision` folder in VS Code.

Open the integrated terminal and ensure the working directory is the project root.

## 4. Run Supplied Demonstrations

Execute:

```powershell
python starter/run_demos.py
```

This runs the supplied demonstration scenarios and generates their outputs.

## 5. Run Custom Evaluation

Execute:

```powershell
python tests/evaluate.py
```

This runs the additional evaluation cases against the decision-making implementation.

## 6. Dependencies

The core decision-making implementation uses Python's standard library and does not require additional package installation.