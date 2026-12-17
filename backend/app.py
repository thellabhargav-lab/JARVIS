from flask import Flask, request, jsonify, render_template_string
import google.generativeai as genai
from dotenv import load_dotenv
from flask_cors import CORS
import os

load_dotenv()
app = Flask(__name__)
CORS(app)

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-3.5-flash")

SYSTEM = "You are JARVIS. Reply in Telugu-English mix, short, funny, max 2 lines. User name is Bhanu Boss."
chats = {}

@app.route("/")
def home():
    html = """
    <html><head><title>JARVIS</title>
    <style>body{font-family:Arial;background:#0f172a;color:white;text-align:center;padding:20px}#chat{height:60vh;overflow:auto;text-align:left;background:#1e293b;padding:15px;border-radius:10px;margin:15px}input{width:55%;padding:12px;border-radius:20px;border:none}button{padding:12px 18px;border-radius:20px;border:none;background:#06b6d4;color:white;font-size:18px}</style>
    </head><body><h1>JARVIS</h1><div id="chat"></div>
    <input id="msg" placeholder="Type chey Bhanu Boss...">
    <button onclick="send()">Send</button>
    <button onclick="listen()">🎤</button>
    <button onclick="speak('Hello Bhanu Boss, I am Jarvis')">🔊 Test</button>
    <script>
    function add(t){document.getElementById('chat').innerHTML+="<p>"+t+"</p>"}
    function speak(t){
      if(window.Android){ Android.speak(t); return; }
      let clean=t.replace(/[^a-zA-Z0-9 .,!?]/g,"");
      speechSynthesis.cancel();
      let u=new SpeechSynthesisUtterance(clean);
      u.lang="en-US"; u.volume=1; u.rate=1;
      speechSynthesis.speak(u);
    }
    function doAction(m){
      let t=m.toLowerCase();
      if(t.includes("play")){
        let song=t.replace("jarvis","").replace("play","").trim();
        speak("Playing "+song+" Bhanu Boss");
        window.open("https://www.youtube.com/results?search_query="+encodeURIComponent(song),"_blank");
        return true;
      }
      if(t.includes("search")){
        let q=t.replace("jarvis","").replace("search","").trim();
        speak("Searching "+q+" Bhanu Boss");
        window.open("https://www.google.com/search?q="+encodeURIComponent(q),"_blank");
        return true;
      }
      if(t.includes("youtube")){
        speak("Opening YouTube Bhanu Boss");
        window.open("https://youtube.com","_blank");
        return true;
      }
      if(t.includes("whatsapp")){
        speak("Opening WhatsApp Bhanu Boss");
        window.open("https://web.whatsapp.com","_blank");
        return true;
      }
      if(t.includes("google")){
        speak("Opening Google Bhanu Boss");
        window.open("https://google.com","_blank");
        return true;
      }
      if(t.includes("time")){
        let time=new Date().toLocaleTimeString("en-IN",{hour:"numeric",minute:"2-digit"});
        add("<b>JARVIS:</b> Time "+time);
        speak("Bhanu Boss, time is "+time.replace(":"," "));
        return true;
      }
      if(t.includes("date")){
        let date=new Date().toLocaleDateString("en-IN");
        add("<b>JARVIS:</b> Date "+date);
        speak("Today is "+date);
        return true;
      }
      return false;
    }
    async function send(text){
      let m=text||document.getElementById('msg').value;
      if(!m)return;
      add("<b>You:</b> "+m); document.getElementById('msg').value="";
      if(doAction(m)) return;
      let r=await fetch("/chat",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({message:m,conversation_id:"bhanu"})});
      let d=await r.json();
      add("<b>JARVIS:</b> "+d.reply); speak(d.reply);
    }
    function listen(){
      let rec=new (window.SpeechRecognition||window.webkitSpeechRecognition)();
      rec.lang="en-IN";
      rec.onresult=e=>send(e.results[0][0].transcript);
      rec.start(); add("<i>Vinthunna Bhanu Boss...</i>");
    }
    </script></body></html>
    """
    return render_template_string(html)

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    msg = data.get("message", "")
    cid = data.get("conversation_id", "default")
    if cid not in chats:
        chats[cid] = model.start_chat(history=[])
    try:
        res = chats[cid].send_message(SYSTEM + "\nUser: " + msg)
        return jsonify({"assistant": "JARVIS", "reply": res.text, "conversation_id": cid})
    except Exception as e:
        print("REAL ERROR:", e)
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))