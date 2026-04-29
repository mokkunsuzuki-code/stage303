# Stage303 REMEDA Verification UI

Stage303 strengthens the REMEDA verification flow by adding a product-style user interface.

This stage converts machine-readable verification results into a human-readable decision screen.

## Overview

Stage303 is the UI enhancement stage after Stage302.

Stage302 focused on proxy API verification.

Stage303 focuses on:

- readable verification results
- clear trust breakdown
- evidence visibility
- deterministic result JSON
- product-style presentation

## What This Stage Shows

The UI displays:

- decision: accept / pending / reject
- trust score
- execution trust
- identity trust
- integrity trust
- time trust
- evidence JSON
- result JSON

## Verification Input Example

```json
{
  "execution": true,
  "identity": true,
  "timestamp": true,
  "workflow": "github-actions"
}
Decision Model

The trust score is calculated from four components:

execution
identity
integrity
time

If all components are valid and the URL can be fetched, the decision becomes:

accept

If partial evidence exists, the decision becomes:

pending

If evidence is insufficient, the decision becomes:

reject
Stage Position

Previous stage:

Stage302: proxy API verification

Current stage:

Stage303: product-style verification UI

Next planned stages:

Stage304: API key authentication
Stage305: SQLite or database logging
Stage306: YubiKey-backed signing
Why This Matters

Stage303 turns verification from a backend result into a visible trust decision.

This is important because external reviewers, users, and partners need to understand not only the result, but also the evidence behind the result.

In short:

Stage302 = verification logic
Stage303 = human-readable trust UI
Run Locally
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py

Open:

http://127.0.0.1:3030
License

MIT License

Copyright (c) 2025 Motohiro Suzuki
