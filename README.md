# My First Project: Beginner Coding Projects and AI Review Application

A beginner-friendly practice repository for learning HTML, CSS, JavaScript, Python, PowerShell, and Jupyter Notebook through small, runnable projects.

This repository combines beginner-friendly projects for HTML, CSS, JavaScript, Python, PowerShell, and Jupyter Notebook with an AI-powered code review and reporting application. It features browser projects, Python practice scripts, PowerShell utilities, and Tkinter-based calculators, including a multifunction scientific calculator available as a standalone application and in a Jupyter notebook.

## GitHub Actions

[![AI Review](https://github.com/Error-cracker-1/My-First-Project/actions/workflows/ai-review.yml/badge.svg)](https://github.com/Error-cracker-1/My-First-Project/actions/workflows/ai-review.yml)
[![Code Coverage Agent](https://github.com/Error-cracker-1/My-First-Project/actions/workflows/code-coverage-agent.yml/badge.svg)](https://github.com/Error-cracker-1/My-First-Project/actions/workflows/code-coverage-agent.yml)
[![CodeQL](https://github.com/Error-cracker-1/My-First-Project/actions/workflows/codeql.yml/badge.svg)](https://github.com/Error-cracker-1/My-First-Project/actions/workflows/codeql.yml)
[![pages-build-deployment](https://github.com/Error-cracker-1/My-First-Project/actions/workflows/pages/pages-build-deployment/badge.svg)](https://github.com/Error-cracker-1/My-First-Project/actions/workflows/pages/pages-build-deployment)
[![README Generator](https://github.com/Error-cracker-1/My-First-Project/actions/workflows/readme-generator.yml/badge.svg)](https://github.com/Error-cracker-1/My-First-Project/actions/workflows/readme-generator.yml)
[![AI Chatbot Tag and Release](https://github.com/Error-cracker-1/My-First-Project/actions/workflows/ai-chatbot-tag-release.yml/badge.svg)](https://github.com/Error-cracker-1/My-First-Project/actions/workflows/ai-chatbot-tag-release.yml)

## Live Website

This repository is hosted with GitHub Pages:

- Main landing page: https://error-cracker-1.github.io/My-First-Project/
- AI review dashboard: https://error-cracker-1.github.io/My-First-Project/dashboard.html

The hosted site is served from the `docs` folder and starts at `docs/index.html`.

## Overview

This repository contains a mix of learning exercises and small experiments, alongside a Flask application for AI-powered code review and reporting. The GitHub Pages site provides a landing page, browser projects, and an AI review dashboard, while the original project folders and beginner scripting practice files are retained.

## Repository Contents

| Path | Description |
| --- | --- |
| `docs/Game Pong/Game 1.html` | Hosted copy of the Pong game. |
| `docs/google83549bbb7ae16ebb.html` | Google Site Verification file. |
| `docs/index.html` | Main GitHub Pages landing page with links to the hosted projects. |
| `docs/dashboard.html` | Hosted AI review dashboard. |
| `scripts/` | AI review, prompt, repository, reporting, and Git utilities. |
| `tests/` | Python tests for repository examples. |
| `web/` | Flask AI review application, templates, and static assets. |
| `app/applet/` | Standalone applet component and package metadata. |
| `prompts/` | Generic and language-specific AI review prompts. |
| `docs/robots.txt` | Robots Exclusion Protocol (REP) file for web crawlers. |
| `docs/styles.css` | Stylesheet for the GitHub Pages landing page. |
| `docs/Web 1/styles.css` | Stylesheet for the hosted Web 1 page. |
| `docs/Web 1/Web.html` | Hosted copy of the Web 1 page. |
| `Game Pong/Game 1.html` | Original browser-based Pong game file. |
| `Jupyter/Calculator.ipynb` | Jupyter notebook featuring a multifunction scientific calculator and a modern scrollable calculator. |
| `Powershell/Test 1.ps1` | Backup script with a number guessing game. |
| `Powershell/Test 2.ps1` | System information dashboard. |
| `Powershell/Test.ps1` | Age-based greeting script. |
| `Python/MultiFunctional Calculator.py` | Tkinter calculator with arithmetic, powers, and square roots. |
| `Python/subtractor.py` | Simple subtractor script. |
| `Python/To Add Three Numbers.py` | Adds three numbers entered by the user. |
| `Python/To Do All Maths Calculations.py` | Basic calculator with add, subtract, multiply, and divide functions. |
| `Python/To Find Area of Rectangle.py` | Rectangle area calculator. |
| `Python/To Find Even And Odd Numbers.py` | Even/odd number checker. |
| `Python/To Find Perimeter Of Rectangle.py` | Rectangle perimeter calculator. |
| `Python/To Multiply Three Numbers.py` | Multiplies three input numbers. |
| `Requirements.txt` | Python and Jupyter dependencies for running the notebook and scripts. |
| `Web 1/Web.html` | Original Web 1 HTML experiment. |

## Featured Projects

### AI Review Web Application

The Flask application in `web/` provides a daily AI code review interface. Utilities in `scripts/` discover repository files, select language-specific prompts, call Gemini, cache reviews, generate reports and dashboards, and manage Git operations. The repository also includes the generated `AI_REPORT.md` report and the hosted `docs/dashboard.html` dashboard.

### GitHub Pages Landing Page

Path: `docs/index.html`

The landing page acts as the public entry point for the repository. It includes quick links to the Pong game, the Web 1 page, and useful learning resources for HTML, CSS, and JavaScript.

### Pong Game

Paths:

- `docs/Game Pong/Game 1.html`
- `Game Pong/Game 1.html`

Highlights:

- Runs directly in the browser
- Includes a scoreboard and canvas-based gameplay
- Includes difficulty/game controls and sound options
- Uses HTML, CSS, and JavaScript

### Web 1 Page

Paths:

- `docs/Web 1/Web.html`
- `Web 1/Web.html`

Highlights:

- Browser-based HTML, CSS, and JavaScript experiment
- Uses a separated CSS file in the hosted `docs/Web 1` version
- Includes visual effects, sound, and on-page controls

### Multifunction & Modern Scrollable Calculators

Paths:

- `Python/MultiFunctional Calculator.py` (Standalone Tkinter application)
- `Jupyter/Calculator.ipynb` (Jupyter notebook)

Highlights:

- **Classic Scientific Calculator**: Supports addition, subtraction, multiplication, division, powers, and square roots with full validation, including a project support link.
- **Modern Scrollable Calculator**: Features custom deep slate dark and nord light themes, dynamic theme toggling, hover effects, and a canvas-based scrollable layout.
- The notebook version contains both calculator implementations, each with clear usage notes, styled controls, and error handling.

## Getting Started

### Open the Hosted Site

Visit:

https://error-cracker-1.github.io/My-First-Project/

### Run the HTML Projects Locally

Open these files in your browser:

- `docs/index.html`
- `Game Pong/Game 1.html`
- `Web 1/Web.html`

### Run a Python Script

From the project root:

python "Python\To Do All Maths Calculations.py"

You can replace that filename with any other script in the `Python` folder.

To run the Tkinter multifunction calculator:

python "Python\MultiFunctional Calculator.py"

### Run the AI Review Web Application

Install its dependencies and start the Flask application from the repository root:

```powershell
pip install -r requirements.txt
$env:PORT = "3000"; python -m web.app
```

### Run the Jupyter Notebook

Install the Python dependencies, then start Jupyter:

pip install -r Requirements.txt
jupyter notebook

Open `Jupyter/Calculator.ipynb` to run the classic scientific calculator or the modern themed scrollable calculator.

### Run a PowerShell Script

From the project root:

powershell -ExecutionPolicy Bypass -File "Powershell\Test.ps1"

## Recent Updates

- Added `google-genai` SDK support and transient error retry logic to the AI review automation.
- Improved Git change tracking and targeted commit handling in AI review workflows.
- Configured the AI Chatbot tag and release workflow.
- Deleted `Jupyter/Test.ipynb`.
- Added the Modern Scrollable Calculator cell to `Jupyter/Calculator.ipynb`, featuring custom dark/light themes, dynamic theme switching, and scrollbar support.
- Updated package dependencies in `Requirements.txt`.
- Added a title and detailed description to `Jupyter/Calculator.ipynb`.
- Improved the notebook calculator layout with styled controls, a clear button, and usage notes.
- Updated `README.md` with a stronger project description and calculator documentation.
- Introduced `Python/MultiFunctional Calculator.py` and `Jupyter/Calculator.ipynb` with a Tkinter multifunction calculator.
- Updated `Jupyter/Test.ipynb` to show GUI message boxes for welcome and guessing-game feedback.
- Added `Jupyter/Test.ipynb` with Tkinter practice applications.
- Expanded `Requirements.txt` with Jupyter Notebook, JupyterLab, widgets, and server dependencies.
- Created a `docs` folder for GitHub Pages hosting.
- Added `docs/index.html` as a clean landing page for project links.
- Separated CSS for hosted pages where needed.
- Added distinct favicons to website pages.
- Retained original project folders alongside the hosted `docs` copies.

## Learning Focus

This repository is useful for practicing:

- AI-assisted code review, reporting, and Flask web applications
- HTML, CSS, and JavaScript
- browser-based project structure
- beginner game development
- Python fundamentals
- Jupyter Notebook experiments
- PowerShell scripting
- publishing a static site with GitHub Pages

## Repository Notes

- This is a practice repository; therefore, some files are small exercises rather than complete applications.
- The `docs` folder hosts the public GitHub Pages version of the site.
- The Pong game is currently the most substantial browser project in the repository.
- The Jupyter notebook utilizes Tkinter, meaning GUI examples should be run in a desktop Python environment.
- The `web` and `scripts` directories contain the AI review application and its reporting tools.

## Future Improvements

Possible next steps for this repo:

- add screenshots or GIFs for the Pong game and website pages
- keep the original and `docs` versions in sync
- add short descriptions for each Python and PowerShell script
- add more markdown notes inside the Jupyter notebook
- move more shared styling into separate CSS files
