from flask import Flask, request
from datetime import datetime

app = Flask(__name__)

# Store all hits in memory so you can review them
hits = []

@app.route('/', methods=['GET', 'POST'])
@app.route('/<path:path>', methods=['GET', 'POST'])
def catch_all(path=""):
    timestamp = datetime.utcnow().isoformat()
    
    # Capture everything about the incoming request
    body = request.get_data(as_text=True)
    headers = dict(request.headers)
    method = request.method
    source_ip = request.remote_addr

    # Build a log entry
    log_entry = {
        "timestamp": timestamp,
        "method": method,
        "path": f"/{path}",
        "source_ip": source_ip,
        "headers": headers,
        "body": body
    }

    # Store it
    hits.append(log_entry)

    # Print to terminal so you can watch live
    print("\n" + "="*60)
    print(f"[{timestamp}] INCOMING HIT")
    print(f"Method  : {method}")
    print(f"Path    : /{path}")
    print(f"From    : {source_ip}")
    print(f"Body    : {body[:500] if body else '(empty)'}")
    print("="*60, flush=True)

    return "logged", 200

# Review page — open this in your browser to see all hits
@app.route('/hits', methods=['GET'])
def show_hits():
    if not hits:
        return "<h2>No hits yet.</h2>"
    
    output = "<h2>OOB Listener — Captured Requests</h2>"
    for i, hit in enumerate(hits):
        output += f"""
        <div style='border:1px solid #ccc; margin:10px; padding:10px;'>
            <b>Hit #{i+1}</b><br>
            <b>Time:</b> {hit['timestamp']}<br>
            <b>Method:</b> {hit['method']}<br>
            <b>Path:</b> {hit['path']}<br>
            <b>From:</b> {hit['source_ip']}<br>
            <b>Body:</b><pre>{hit['body'][:1000] if hit['body'] else '(empty)'}</pre>
        </div>
        """
    return output

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=9001)