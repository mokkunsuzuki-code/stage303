from flask import Flask, render_template_string, request
import hashlib
import json
import datetime
import urllib.request

app = Flask(__name__)

STAGE = 303

HTML = """
<!doctype html>
<html lang="ja">
<head>
  <meta charset="utf-8">
  <title>Stage303 REMEDA Verification UI</title>
  <style>
    body {
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      background: #0f172a;
      color: #e5e7eb;
    }
    .container {
      max-width: 980px;
      margin: 40px auto;
      padding: 24px;
    }
    .hero {
      background: linear-gradient(135deg, #1e3a8a, #0f766e);
      border-radius: 24px;
      padding: 32px;
      box-shadow: 0 20px 60px rgba(0,0,0,.35);
    }
    h1 { margin: 0 0 8px; font-size: 34px; }
    .subtitle { color: #d1d5db; font-size: 16px; }
    .card {
      background: #111827;
      border: 1px solid #334155;
      border-radius: 20px;
      padding: 24px;
      margin-top: 24px;
    }
    label {
      display: block;
      margin-top: 16px;
      font-weight: 700;
    }
    input, textarea {
      width: 100%;
      box-sizing: border-box;
      margin-top: 8px;
      padding: 14px;
      border-radius: 12px;
      border: 1px solid #475569;
      background: #020617;
      color: #e5e7eb;
      font-size: 14px;
    }
    textarea { min-height: 160px; }
    button {
      margin-top: 20px;
      padding: 14px 22px;
      border: 0;
      border-radius: 999px;
      background: #22c55e;
      color: #052e16;
      font-weight: 800;
      cursor: pointer;
    }
    .badge {
      display: inline-block;
      padding: 8px 14px;
      border-radius: 999px;
      font-weight: 800;
      margin-top: 12px;
    }
    .accept { background: #16a34a; color: white; }
    .reject { background: #dc2626; color: white; }
    .pending { background: #f59e0b; color: #111827; }
    pre {
      background: #020617;
      padding: 16px;
      border-radius: 14px;
      overflow: auto;
      border: 1px solid #334155;
    }
    .grid {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 12px;
      margin-top: 16px;
    }
    .metric {
      background: #020617;
      border: 1px solid #334155;
      border-radius: 14px;
      padding: 16px;
      text-align: center;
    }
    .metric strong {
      display: block;
      font-size: 24px;
      margin-top: 6px;
    }
  </style>
</head>
<body>
  <div class="container">
    <div class="hero">
      <h1>Stage303 REMEDA Verification UI</h1>
      <div class="subtitle">
        Stage302 の検証ロジックを、人が判断しやすい製品UIとして表示する段階です。
      </div>
    </div>

    <div class="card">
      <h2>検証フォーム</h2>
      <form method="post">
        <label>検証URL</label>
        <input name="url" value="{{ url }}" placeholder="https://example.com">

        <label>Manifest JSON</label>
        <textarea name="manifest">{{ manifest }}</textarea>

        <button type="submit">確認する</button>
      </form>
    </div>

    {% if result %}
    <div class="card">
      <h2>判定結果</h2>
      <span class="badge {{ result.decision }}">{{ result.decision | upper }}</span>

      <div class="grid">
        <div class="metric">Execution<strong>{{ result.breakdown.execution }}</strong></div>
        <div class="metric">Identity<strong>{{ result.breakdown.identity }}</strong></div>
        <div class="metric">Integrity<strong>{{ result.breakdown.integrity }}</strong></div>
        <div class="metric">Time<strong>{{ result.breakdown.time }}</strong></div>
      </div>

      <h3>Evidence</h3>
      <pre>{{ result.evidence | tojson(indent=2) }}</pre>

      <h3>Result JSON</h3>
      <pre>{{ result | tojson(indent=2) }}</pre>
    </div>
    {% endif %}
  </div>
</body>
</html>
"""

def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def fetch_url(url: str):
    try:
        with urllib.request.urlopen(url, timeout=5) as r:
            body = r.read()
        return True, hashlib.sha256(body).hexdigest()
    except Exception:
        return False, None

def verify(url, manifest_text):
    try:
        manifest = json.loads(manifest_text)
        manifest_present = True
    except Exception:
        manifest = {}
        manifest_present = False

    execution = 1 if manifest.get("execution") is True else 0
    identity = 1 if manifest.get("identity") is True else 0
    time = 1 if manifest.get("timestamp") is True else 0
    integrity = 1 if manifest_present else 0

    url_fetch_ok, url_sha256 = fetch_url(url)

    breakdown = {
        "execution": execution,
        "identity": identity,
        "integrity": integrity,
        "time": time
    }

    score = sum(breakdown.values()) / 4

    if score == 1 and url_fetch_ok:
        decision = "accept"
    elif score >= 0.5:
        decision = "pending"
    else:
        decision = "reject"

    return {
        "stage": STAGE,
        "decision": decision,
        "trust_score": score,
        "breakdown": breakdown,
        "evidence": {
            "url": url,
            "url_fetch_ok": url_fetch_ok,
            "url_sha256": url_sha256,
            "manifest_present": manifest_present,
            "manifest_sha256": sha256_text(manifest_text),
            "workflow": manifest.get("workflow"),
            "checked_at": datetime.datetime.utcnow().isoformat() + "Z"
        }
    }

@app.route("/", methods=["GET", "POST"])
def index():
    default_manifest = json.dumps({
        "execution": True,
        "identity": True,
        "timestamp": True,
        "workflow": "github-actions"
    }, indent=2)

    url = "https://example.com"
    manifest = default_manifest
    result = None

    if request.method == "POST":
        url = request.form.get("url", "")
        manifest = request.form.get("manifest", "")
        result = verify(url, manifest)

    return render_template_string(
        HTML,
        url=url,
        manifest=manifest,
        result=result
    )

if __name__ == "__main__":
    app.run(debug=True, port=3030)
