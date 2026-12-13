from flask import Flask, request, jsonify, render_template_string
import google.generativeai as genai
from dotenv import load_dotenv
from flask_cors import CORS
import os

load_dotenv()
app = Flask(__name__)
CORS(app)

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-3.8-flash")

SYSTEM = "You are JARVIS, a smart AI assistant like in Iron Man. Your boss is Bhanu. Talk in friendly Telugu + English mix (Tanglish). Keep answers short and funny."

# Memory - conversation wise
chats = {}

@app.route("/")
def home():
    html = """<html><head><title>JARVIS</title><style>body{font-family:Arial;background:#0f172a;color:white;display:flex;justify-content:center}.box{width:90%;max-width:500px;margin-top:30px}#chat{height:400px;overflow-y:auto;background:#1e293b;padding:15px;border-radius:10px}.msg{margin:8px 0;padding:10px;border-radius:10px}.user{background:#2563eb;text-align:right}.ai{background:#334155}input{width:78%;padding:12px;border-radius:8px;border:none}button{width:20%;padding:12px;background:#22c55e;border:none;border-radius:8px;color:white}</style></head><body><div class="box"><h2>🤖 JARVIS - Gemini Free</h2><div id="chat"></div><br><input id="inp" placeholder="JARVIS ki emaina adugu..."><button onclick="send()">Send</button><script>async function send(){let inp=document.getElementById('inp');let msg=inp.value;if(!msg) return;document.getElementById('chat').innerHTML+='<div class="msg user">'+msg+'</div>';inp.value='';let res=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:msg,conversation_id:'test1'})});let data=await res.json();let reply=data.reply||('ERROR: '+data.error);document.getElementById('chat').innerHTML+='<div class="msg ai"><b>JARVIS:</b> '+reply+'</div>';}</script></div></body></html>"""
    return render_template_string(html)

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    msg = data.get("message", "")
    cid = data.get("conversation_id", "default")
    if cid not in chats:
        chats[cid] = model.start_chat(history=[])
    try:
        full_msg = SYSTEM + "\nUser: " + msg
        res = chats[cid].send_message(full_msg)
        return jsonify({"assistant": "JARVIS", "reply": res.text, "conversation_id": cid})
    except Exception as e:
        print("REAL ERROR:", e)
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)