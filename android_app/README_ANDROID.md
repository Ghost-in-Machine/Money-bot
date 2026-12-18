# MoneyAI Android Monitor

This is a Kivy Android client for the MoneyAI MT5 backend. It monitors both broker workers through the backend's authenticated `GET /status` endpoint. It does not execute trades on Android; the Windows VPS/computer runs MT5 and the trading workers.

## Build APK

Build on Linux (Kali can work, but Ubuntu is generally easier for Buildozer):

```bash
cd android_app
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip setuptools wheel buildozer cython
buildozer android debug
```

The APK is normally produced in `bin/`. Install it on Android and enter the VPS HTTPS API URL and the API token from the backend `.env`.

## Secure the API

- Deploy the API behind HTTPS and authentication, preferably accessible only through a VPN.
- Do not expose the backend directly on public port 8000.
- Use a long random API token and do not commit it to GitHub.
- The app rejects plain HTTP URLs and stores the token in the app's private JSON storage. Android app storage is not a substitute for a dedicated secrets vault.

## Add to the existing MoneyAI app

Copy `src/moneyai_mobile/` into the existing project's `src/moneyai_mobile/` directory. In the existing Kivy `main.py`, import `MoneyAIMonitor` and add it as a screen/widget in the current app rather than replacing the existing app entry point:

```python
from moneyai_mobile.monitor import MoneyAIMonitor

# Example: add to an existing BoxLayout or ScreenManager
root.add_widget(MoneyAIMonitor())
```

Add `requests` to the existing `buildozer.spec` requirements and ensure `INTERNET` is included in `android.permissions`. Keep the user's existing app title, package name, API settings, and other requirements intact.

## Current scope

Read-only live monitoring: broker snapshots, balances, equity, floating P/L, daily loss lock, open positions, and recent execution events. Remote pause/resume/close-all controls are intentionally not exposed by this Android client until authenticated control endpoints and broker-side safeguards are implemented and tested.
