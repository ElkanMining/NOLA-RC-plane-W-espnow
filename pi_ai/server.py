#!/usr/bin/env python3
"""Tiny web chat for a local Ollama model. Runs on the Raspberry Pi.

Stdlib only, no pip install. Serves one HTML page and streams the model's
reply token by token. Open http://<pi-ip>:8000 from any phone or PC on the
same network.

Run:  python3 server.py
Stop: Ctrl+C
"""
import json
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

MODEL = "llama3.2:3b"        # change to any model you pulled with `ollama pull`
OLLAMA = "http://127.0.0.1:11434/api/chat"
PORT = 8000

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Pi AI</title>
<style>
  :root { color-scheme: light dark; }
  * { box-sizing: border-box; }
  body { margin: 0; font-family: system-ui, sans-serif; height: 100dvh;
         display: flex; flex-direction: column; }
  header { padding: .6rem 1rem; font-weight: 600; border-bottom: 1px solid #8884; }
  #log { flex: 1; overflow-y: auto; padding: 1rem; display: flex;
         flex-direction: column; gap: .6rem; }
  .msg { padding: .6rem .8rem; border-radius: .7rem; max-width: 85%;
         white-space: pre-wrap; line-height: 1.4; }
  .me  { align-self: flex-end;   background: #2563eb; color: #fff; }
  .ai  { align-self: flex-start; background: #8882; }
  form { display: flex; gap: .5rem; padding: .6rem; border-top: 1px solid #8884; }
  textarea { flex: 1; resize: none; font: inherit; padding: .5rem;
             border-radius: .5rem; border: 1px solid #8886; background: transparent;
             color: inherit; }
  button { font: inherit; padding: 0 1rem; border-radius: .5rem; border: 0;
           background: #2563eb; color: #fff; cursor: pointer; }
  button:disabled { opacity: .5; cursor: default; }
</style>
</head>
<body>
<header>Pi AI &mdash; MODEL_NAME</header>
<div id="log"></div>
<form id="f">
  <textarea id="box" rows="1" placeholder="Ask something&hellip;" autofocus></textarea>
  <button id="send">Send</button>
</form>
<script>
const log = document.getElementById("log");
const box = document.getElementById("box");
const form = document.getElementById("f");
const send = document.getElementById("send");
const history = [];

function add(cls, text) {
  const d = document.createElement("div");
  d.className = "msg " + cls;
  d.textContent = text;
  log.appendChild(d);
  log.scrollTop = log.scrollHeight;
  return d;
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const text = box.value.trim();
  if (!text) return;
  box.value = "";
  send.disabled = true;
  add("me", text);
  history.push({ role: "user", content: text });
  const bubble = add("ai", "");
  let reply = "";
  try {
    const res = await fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ messages: history }),
    });
    const reader = res.body.getReader();
    const dec = new TextDecoder();
    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      reply += dec.decode(value, { stream: true });
      bubble.textContent = reply;
      log.scrollTop = log.scrollHeight;
    }
    history.push({ role: "assistant", content: reply });
  } catch (err) {
    bubble.textContent = "[error: " + err + "]";
  }
  send.disabled = false;
  box.focus();
});

// Enter sends, Shift+Enter makes a new line.
box.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    form.requestSubmit();
  }
});
</script>
</body>
</html>"""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass  # quiet

    def do_GET(self):
        if self.path != "/":
            self.send_error(404)
            return
        body = PAGE.replace("MODEL_NAME", MODEL).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path != "/chat":
            self.send_error(404)
            return
        length = int(self.headers.get("Content-Length", 0))
        try:
            data = json.loads(self.rfile.read(length))
            messages = data["messages"]
        except (ValueError, KeyError):
            self.send_error(400, "bad request")
            return

        payload = json.dumps({
            "model": MODEL,
            "messages": messages,
            "stream": True,
        }).encode("utf-8")
        req = urllib.request.Request(
            OLLAMA, data=payload,
            headers={"Content-Type": "application/json"},
        )

        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        try:
            with urllib.request.urlopen(req) as upstream:
                for line in upstream:          # Ollama sends one JSON object per line
                    line = line.strip()
                    if not line:
                        continue
                    obj = json.loads(line)
                    chunk = obj.get("message", {}).get("content", "")
                    if chunk:
                        self.wfile.write(chunk.encode("utf-8"))
                        self.wfile.flush()
                    if obj.get("done"):
                        break
        except Exception as err:               # noqa: BLE001 - show any failure in the browser
            try:
                self.wfile.write(("[server error: " + str(err) + "]").encode("utf-8"))
            except OSError:
                pass


if __name__ == "__main__":
    print("Pi AI chat on http://0.0.0.0:%d  (model: %s)" % (PORT, MODEL))
    print("Open it from your phone at  http://<pi-ip>:%d" % PORT)
    print("Ctrl+C to stop.")
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
