import os, requests
from flask import Flask, request, jsonify, Response
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

GROQ_KEY = os.environ.get("GROQ_API_KEY", "")
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"

HTML_UI = """<!DOCTYPE html>
<html lang="uz">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>✦ Miku Ultra Cloud</title>
<style>
  *{box-sizing:border-box;margin:0;padding:0;font-family:sans-serif}
  body{background:#131314;color:#e3e3e3;display:flex;flex-direction:column;height:100vh}
  .top{padding:14px 18px;border-bottom:1px solid #282a2c;display:flex;justify-content:space-between;align-items:center}
  .spark{background:linear-gradient(135deg,#4285f4,#9b72cb,#d96570);-webkit-background-clip:text;-webkit-text-fill-color:transparent;font-size:20px;font-weight:bold}
  #chat{flex:1;overflow-y:auto;padding:16px;display:flex;flex-direction:column;gap:14px}
  .u{align-self:flex-end;background:#282a2c;padding:12px 16px;border-radius:18px 18px 4px 18px;max-width:82%}
  .a{align-self:flex-start;display:flex;gap:10px;max-width:92%;line-height:1.55;white-space:pre-wrap}
  .bar{padding:12px;display:flex;gap:8px;background:#131314}
  input{flex:1;background:#1e1f20;border:1px solid #333537;color:#fff;padding:12px 16px;border-radius:24px;outline:none;font-size:15px}
  button{background:#a8c7fa;color:#041e49;border:none;padding:0 20px;border-radius:24px;font-weight:bold}
</style>
</head>
<body>
  <div class="top"><span class="spark">✦ Miku Ultra Cloud</span><span style="font-size:12px;color:#8e918f">Llama-3.3 70B • Online</span></div>
  <div id="chat"><div class="a"><span>✦</span><div>Salom, xo'jayin! Men 24/7 bulutli serverda ishga tushdim. Nima yordam kerak?</div></div></div>
  <div class="bar"><input id="i" placeholder="Miku'ga yozing..." onkeydown="if(event.key==='Enter')s()"><button onclick="s()">➤</button></div>
<script>
let h=[{role:"system",content:"Sening isming Miku. Sen ultra-aqlli, quvnoq va mehribon qiz AI yordamchisan. Foydalanuvchiga 'xo'jayin' deb o'zbek tilida aniq va foydali javob ber."}];
async function s(){
  const i=document.getElementById("i"),t=i.value.trim();if(!t)return;i.value="";
  const c=document.getElementById("chat");c.innerHTML+=`<div class="u">${t}</div>`;
  h.push({role:"user",content:t});
  const w=document.createElement("div");w.className="a";w.innerHTML="<span>✦</span><div>O'ylamoqda...</div>";c.appendChild(w);c.scrollTop=c.scrollHeight;
  const r=await fetch("/chat",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({messages:h.slice(-12)})});
  const d=await r.json();w.innerHTML=`<span>✦</span><div>${d.reply}</div>`;h.push({role:"assistant",content:d.reply});c.scrollTop=c.scrollHeight;
}
</script>
</body>
</html>"""

@app.route("/", methods=["GET"])
def home():
    return Response(HTML_UI, mimetype="text/html")

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(force=True)
    msgs = data.get("messages", [])
    if not msgs or msgs[0].get("role") != "system":
        msgs.insert(0, {"role": "system", "content": "Sening isming Miku. Foydalanuvchiga 'xo'jayin' deb o'zbek tilida javob ber."})
    try:
        r = requests.post(GROQ_URL, headers={"Authorization": f"Bearer {GROQ_KEY}", "Content-Type": "application/json"},
                          json={"model": "llama-3.3-70b-versatile", "messages": msgs, "temperature": 0.6, "max_tokens": 800}, timeout=25)
        ans = r.json()["choices"][0]["message"]["content"].strip()
        return jsonify({"reply": ans, "model": "Groq Llama-3.3 70B"})
    except Exception as e:
        return jsonify({"reply": f"Server xatosi: {e}", "model": "Error"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
