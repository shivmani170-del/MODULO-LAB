# MODULO LAB — Deployment Checklist

## Before pushing to GitHub

- Keep `app.py`, `applications/`, `mathematics/`, `templates/`, `static/`, `requirements.txt`, `render.yaml`, and `Procfile`.
- Do not upload `.venv/`, `venv/`, `__pycache__/`, `.pytest_cache/`, `.env`, passwords, API keys, or private tokens.
- Confirm the repository is public or connect it privately through Render's GitHub integration.

## Render Blueprint deployment

1. Push the contents of this folder to a GitHub repository.
2. In Render, choose **New → Blueprint** and select the repository.
3. Review the service named `modulo-lab` and deploy it.
4. Wait for the build and deployment to finish, then open the generated Render URL.
5. Test `/`, `/calculators`, `/rsa`, `/applications?tool=rainfall`, `/applications?tool=scheduling`, `/simulations`, and `/quiz`.
6. Test at least one successful calculation and one invalid input in each major module.

## Manual Web Service settings

- Runtime: Python
- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn --workers 1 --threads 4 --timeout 120 --bind 0.0.0.0:$PORT app:app`
- Health check path: `/`

## Local Windows setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Gunicorn is intentionally skipped on Windows by the platform marker in `requirements.txt`; Render runs on Linux and installs it.

## Verification status for this prepared archive

- Python source compilation: passed.
- JavaScript syntax checks: passed.
- Render YAML syntax check: passed.
- Pure mathematical/application test files available in this environment: 18 passed.
- Full Flask route/integration tests: not executed in this environment because Flask is not installed here and package installation could not reach the package index. Run `pytest -v` locally after installing `requirements.txt`, then verify the deployed service in a browser.

No Hack2Skill score or 100% security guarantee is promised. Re-run the Hack2Skill evaluator after deployment and use its feedback for any remaining fixes.
