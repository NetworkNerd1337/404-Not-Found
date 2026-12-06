# Troubleshooting

The problems learners hit most often, and how to get past them.

## The server will not start

**"No .venv found" from run.sh.**
Run Lab 00 first: `python3 -m venv .venv`, then
`.venv/bin/pip install -r requirements.txt`, from the repo root.

**"Address already in use" / port 8000 is taken.**
Something is already listening on port 8000. Either stop it, or
start Uvicorn on another port:
`.venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8001`
— and use that port in your curl commands.

**"ModuleNotFoundError: No module named 'fastapi'".**
The packages were installed into a different Python than the one
running the server. Use the venv's Python:
`.venv/bin/python -m uvicorn ...`, or activate the venv first.

## Requests fail

**curl returns "Connection refused".**
The server is not running, or it was started from the wrong
directory. `run.sh` must be run from the repo root. Check the
terminal where you started it — Uvicorn prints the address it is
listening on.

**Everything returns 401.**
You are calling a write endpoint without a token. Reads are
public; writes need `Authorization: Bearer tok-admin-001`. See
[Lab 02](Lab-02-Auth-Tokens).

**Everything returns 429.**
You hit the rate limit: 5 order creations per 60 seconds per
token. Wait for the `Retry-After` header's number of seconds, or
restart the server to clear the counters. See
[Lab 06](Lab-06-Rate-Limits-Idempotency).

**A verify script fails on a lab you have not broken yet.**
Something from an earlier lab is still broken. Run
`python labs/reset-all.py` from the repo root to restore the whole
app, then re-run the verify script.

## The verify scripts

**"ModuleNotFoundError" when running a verify script.**
Run it with the venv's Python (`.venv/bin/python`) or from an
environment with FastAPI installed. The scripts need the same
packages as the app.

**A verify script passes when the app is broken.**
That should not happen — the drills in the test suite check that
every break makes its verify fail. If it does, open an issue with
the lab name and the verify output.

**The tests fail with import errors.**
Run them from the repo root with the venv's Python:
`PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest tests/ -q
-p no:cacheprovider`.

## Still stuck

Open an issue on the repo with the lab name, the command you ran,
and the full output. Copy the output — "it didn't work" is not
enough to help with.

Next: [FAQ](FAQ)
