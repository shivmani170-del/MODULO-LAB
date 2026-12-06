# MODULO LAB — Modular Arithmetic and Its Real-Life Applications

> **"Don't just calculate the answer. Understand the mathematics, visualize the process, and discover where it is used in the real world."**

## 1. Project Introduction

**MODULO LAB** is a full-stack interactive VTU Engineering Mathematics laboratory built around **Python 3**, **Flask**, **SymPy**, **NumPy**, **Matplotlib**, **HTML5/CSS3**, **JavaScript**, **Chart.js**, and **HTML5 Canvas**. Every calculation runs in Python using exact integer and symbolic arithmetic and automatically renders a universal **"WHERE IS THIS USED IN REAL LIFE?"** section using the user's actual calculated values alongside a live visual simulation.

## 2. Project Objectives

1. Cover all 12 prescribed VTU Engineering Mathematics topics on modular arithmetic and number theory interactively.
2. Perform all core mathematical, cryptographic, polynomial, and statistical computations in Python 3.
3. Provide step-by-step solutions and formula breakdowns for every calculation.
4. Automatically connect every calculation result to a dynamic, accurate real-life application in computer science, engineering, or everyday life.
5. Demonstrate textbook RSA key generation, encryption, and decryption with explicit security caveats.
6. Provide interactive real-world applications (Calendar, Seasonal Cycles, Rainfall Analysis, Clock Arithmetic, Employee Shift Scheduling, ISBN-10 Verification) and 10 live controllable simulations.

## 3. Features

- **Universal Calculation Result Component:** Every calculator displays (A) Result, (B) Formula & Step-by-step working, (C–E) Automatic **"WHERE IS THIS USED IN REAL LIFE?"** using actual calculated values, (F) Interactive Canvas Simulation (Start/Pause/Resume/Reset/Speed), and (G) Related concepts.
- **10 Mathematical Modules:** Division/Modular Arithmetic (`mod`, `add`, `sub`, `mul`, `pow`), Congruence Checker, Linear Congruence Solver, Remainder Theorem & Polynomial Solver (ordinary + modular roots via SymPy), Linear Diophantine Solver, Chinese Remainder Theorem (coprime & compatible non-coprime), Euler's Theorem, Wilson's Theorem, Fermat's Little Theorem, and RSA Laboratory.
- **Real-Life Calculation Lab:** Calendar & Weekday (mod 7 + Python `datetime`), Seasonal Cycle (mod 12 with configurable boundaries), Rainfall & Monsoon Historical Analysis (NumPy + Matplotlib + Chart.js + CSV upload), Digital/Analog Clock (mod 12/24/60), Employee Shift Rotation (mod 3/k), and ISBN-10 Check Digit (mod 11).
- **Interactive Simulation Laboratory:** 10 controllable animations driven by Python-computed outputs.
- **Practice & Quiz Module:** 15 Beginner, Intermediate, and Advanced problems graded by Python.

## 4. Technologies Used

- **Primary Language:** Python 3.12+
- **Backend & Math Libraries:** Flask, SymPy, NumPy, Matplotlib
- **Frontend:** HTML5, CSS3 (Dark Navy Glassmorphism), Vanilla JavaScript, Chart.js, HTML5 Canvas
- **Testing:** `pytest` (39 automated unit and integration tests)

## 5. Folder Structure

```text
.
├── app.py                     # Flask application & 20+ REST/page endpoints
├── requirements.txt           # Python package dependencies
├── pytest.ini                 # Pytest configuration
├── README.md                  # Setup and usage documentation
├── PROJECT_REPORT.md          # Complete 20-section VTU project report structure
│
├── mathematics/               # Exact Python mathematical computation engine
│   ├── common.py              # Extended GCD, mod inverse, binary mod_pow, validation
│   ├── modular.py             # Division algorithm & modular operations
│   ├── congruences.py         # Congruence checker (a ≡ b mod n)
│   ├── linear_congruences.py  # ax ≡ b (mod n) solver
│   ├── polynomial.py          # SymPy Remainder Theorem & polynomial solver
│   ├── diophantine.py         # ax + by = c solver & integer lattice points
│   ├── chinese_remainder.py   # Coprime & generalized CRT solver
│   ├── euler.py               # Euler's totient φ(n) & theorem verifier
│   ├── wilson.py              # Wilson's primality theorem verifier
│   ├── fermat.py              # Fermat's Little Theorem verifier
│   ├── rsa.py                 # RSA key generation, encryption, decryption
│   └── quiz.py                # Practice & quiz question bank + grader
│
├── applications/              # Real-world engineering & everyday applications
│   ├── calendar.py            # Mod 7 weekday + Python datetime calculator
│   ├── seasons.py             # Mod 12 seasonal calendar cycle simulator
│   ├── rainfall.py            # NumPy + Matplotlib historical rainfall analyzer
│   ├── clock.py               # Mod 12/24/60 clock simulator
│   ├── scheduling.py          # Mod k employee shift rotation generator
│   └── isbn.py                # Mod 11 ISBN-10 generator & verifier
│
├── templates/                 # Jinja2 HTML templates (20 navigation items)
│   ├── base.html
│   ├── index.html
│   ├── introduction.html
│   ├── concepts.html
│   ├── calculators.html
│   ├── rsa.html
│   ├── applications.html
│   ├── simulations.html
│   ├── quiz.html
│   └── conclusion.html
│
├── static/
│   ├── css/style.css          # Dark scientific computing UI styles
│   └── js/
│       ├── main.js            # Universal Calculation Result Component & API client
│       ├── simulations.js     # 10+ HTML5 Canvas interactive animations
│       └── charts.js          # Chart.js integration
│
└── tests/                     # Automated pytest suite
    ├── test_modular.py
    ├── test_theorems.py
    ├── test_rsa.py
    ├── test_applications.py
    └── test_real_life.py
```

## 6. Installation & Python Environment Setup

```powershell
# 1. Create and activate a virtual environment (recommended)
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Install dependencies
pip install -r requirements.txt
```

### Dependencies (`requirements.txt`)

- `Flask>=3.1.0`
- `sympy>=1.14.0`
- `numpy>=2.0.0`
- `matplotlib>=3.9.0`
- `pytest>=8.0.0`

## 7. How to Run the Flask Application

```powershell
python app.py
```

Then open your browser and visit:

`http://127.0.0.1:5000`

## 8. How to Run Automated Tests

```powershell
pytest -v
```

All 39 tests verify exact mathematical results, RSA encryption/decryption vectors (`p=61, q=53, e=17, M=65 -> C=2790 -> M=65`), real-life applications, error handling, all 20 frontend routes, and dynamic `"WHERE IS THIS USED IN REAL LIFE?"` responses across every API endpoint.

## 9. Deploy to Render (Free Web Service)

This repository includes `render.yaml` and a `Procfile` for Render. The Render configuration installs the dependencies and starts Flask with Gunicorn.

1. Push the project folder to a GitHub repository (include `render.yaml`, `requirements.txt`, and all source folders).
2. In Render, choose **New → Blueprint** and connect the GitHub repository, or create a **New Web Service** from that repository.
3. If creating the service manually, use these settings:
   - Runtime: **Python**
   - Build command: `pip install -r requirements.txt`
   - Start command: `gunicorn --workers 1 --threads 4 --timeout 120 --bind 0.0.0.0:$PORT app:app`
4. Deploy and open the public `onrender.com` URL. Test the home page, calculators, RSA, rainfall analysis, scheduling, and quiz.

The project is configured for Python 3.12. Gunicorn is installed on Linux deployments and skipped on Windows local development. Render's free service may sleep after inactivity, so the first request after idle time can take longer.

**Production notes:** The application limits JSON request bodies to 1 MB, returns generic messages for unexpected server errors, logs details server-side, and applies baseline browser security headers. The textbook RSA module uses small example primes and raw RSA for teaching only; do not use it to protect real secrets.

## 10. Security and Testing Notes

Run tests locally after installing dependencies:

```powershell
pytest -v
```

The quiz and scheduling interfaces escape user-controlled values before inserting them into HTML. The application still needs ongoing review and testing; no automated score or security guarantee is implied by these changes.
