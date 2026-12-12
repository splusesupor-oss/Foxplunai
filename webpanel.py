import os, json, subprocess, urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HOME = os.path.expanduser("~")
MANAGE = HOME + "/bot-manager/manage.sh"
MANUAL = HOME + "/.fox-server-manager/manual-stop"
PORT = 8765

BOTS = [
    {"id":"foxora","name":"CHARLIE","role":"General / Group Management","color":"green"},
    {"id":"foxora2","name":"DENNIS","role":"Chief of Staff / Delegation","color":"blue"},
    {"id":"antispam","name":"MAC","role":"Research / Anti-Spam","color":"orange"},
    {"id":"codes","name":"DEE","role":"Content / Coding","color":"purple"},
    {"id":"foxchanel","name":"FRANK","role":"DevOps / Infrastructure","color":"red"},
    {"id":"aifox","name":"CRICKET","role":"Tools / Task Capture","color":"yellow"},
]

PAGE = r"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1">
<title>FOX COMMAND CENTER</title>
<style>
*{box-sizing:border-box}
body{margin:0;background:#070910;color:#e8faff;font-family:Arial,sans-serif;
background-image:linear-gradient(#17202b22 1px,transparent 1px),
linear-gradient(90deg,#17202b22 1px,transparent 1px);
background-size:28px 28px}
header{padding:24px 16px 16px;text-align:center;border-bottom:1px solid #00e5ff55}
h1{font-size:23px;letter-spacing:3px;color:#00e5ff;text-shadow:0 0 15px #00e5ff;margin:0}
.sub{color:#8497a7;font-size:12px;margin-top:8px;letter-spacing:2px}
main{max-width:900px;margin:auto;padding:16px}
.metrics{display:grid;grid-template-columns:repeat(2,1fr);gap:10px;margin-bottom:24px}
.metric{background:#101522;border:1px solid #34465b;border-radius:8px;padding:14px}
.metric small{display:block;color:#9aabba;letter-spacing:1px}
.metric strong{display:block;font-size:25px;margin-top:8px;color:#00e5ff}
.section{color:#00e5ff;letter-spacing:3px;margin:22px 0 14px}
.cards{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:13px}
.card{background:linear-gradient(145deg,#111827,#090d17);border:1px solid #38505d;
border-radius:10px;padding:15px;box-shadow:0 0 14px #00e5ff0a}
.card.green{border-color:#20c87888}.card.blue{border-color:#478dff88}
.card.orange{border-color:#ff9b4388}.card.purple{border-color:#c45cff88}
.card.red{border-color:#ff555588}.card.yellow{border-color:#e7d34c88}
.top{display:flex;justify-content:space-between;align-items:center;gap:6px}
.priority{font-size:11px;color:#f5dc53}
.name{font-weight:bold;letter-spacing:1px}
.status{font-size:11px;font-weight:bold}
.online{color:#39f58a}.offline{color:#ff5555}
.botid{color:#00e5ff;font-size:13px;margin-top:13px}
.role{font-size:12px;color:#91a0b1;min-height:30px;margin:5px 0 15px}
.actions{display:grid;grid-template-columns:1fr 1fr;gap:7px}
button{border:1px solid #435365;background:#101b28;color:white;border-radius:6px;
padding:11px 5px;font-weight:bold;font-size:12px;cursor:pointer}
button:active{transform:scale(.97)}
.start{border-color:#19d978;color:#39f58a}
.stop{border-color:#ff5252;color:#ff6666}
.restart{border-color:#00cde9;color:#00e5ff}
.logs{grid-column:span 2;border-color:#a45cff;color:#d4a0ff}
button:disabled{opacity:.45}
.phone{margin-top:24px;padding:16px;background:#101522;border:1px solid #00d9df66;
border-radius:9px;line-height:2;color:#c7d7e3;font-size:13px}
.phone b{color:#00e5ff}
.footer{text-align:center;color:#536879;font-size:11px;padding:24px}
#modal{display:none;position:fixed;inset:0;background:#000d;z-index:5;padding:18px}
.dialog{background:#0d1421;border:1px solid #00e5ff;border-radius:10px;
max-width:700px;margin:8vh auto;padding:15px}
.dialog h3{color:#00e5ff}
pre{white-space:pre-wrap;overflow:auto;max-height:55vh;color:#b9ffce;font-size:12px}
.close{width:100%;margin-top:10px;border-color:#00e5ff}
.owner-button{width:100%;margin-bottom:14px;padding:15px;border-color:#00e5ff;color:#00e5ff;font-size:14px}
.owner-search{display:none;width:100%;padding:12px;margin:10px 0;background:#101b28;color:white;border:1px solid #00e5ff;border-radius:6px}
@media(max-width:480px){.cards{grid-template-columns:1fr}h1{font-size:20px}}
</style>
</head>
<body>
<header>
<h1>★ FOX COMMAND CENTER ★</h1>
<div class="sub">TERMUX SERVER CONTROL</div>
</header>
<main>
<div class="metrics">
<div class="metric"><small>TOTAL BOTS</small><strong>6</strong></div>
<div class="metric"><small>ACTIVE</small><strong id="active">...</strong></div>
<div class="metric"><small>SUPERVISOR</small><strong id="supervisor">...</strong></div>
<div class="metric"><small>ACTIVE JOBS</small><strong id="jobs">...</strong></div>
</div>
<button class="owner-button" onclick="showOwners()">👑 REGISTERED GROUP OWNERS</button>
<div class="section">━━━━━━ AGENTS ━━━━━━</div>
<div class="cards" id="cards"></div>
<div class="section">━━━━━━ PHONE STATUS ━━━━━━</div>
<div class="phone">
<div>RAM: <b id="ram">...</b></div>
<div>CPU Load: <b id="cpu">...</b></div>
<div>Battery: <b id="battery">...</b></div>
<div>Uptime: <b id="uptime">...</b></div>
<div>Last refresh: <b id="updated">...</b></div>
</div>
<div class="footer">FOX SYSTEMS • LOCAL CONTROL PANEL</div>
</main>
<div id="modal"><div class="dialog">
<h3 id="logtitle">BOT LOGS</h3>
<input id="ownersearch" class="owner-search" placeholder="Search group or owner ID..." oninput="filterOwners()">
<pre id="logcontent">Loading...</pre>
<button class="close" onclick="closeLogs()">CLOSE</button>
</div></div>
<script>
const bots=[
["foxora","CHARLIE","General / Group Management","P1","green"],
["foxora2","DENNIS","Chief of Staff / Delegation","P2","blue"],
["antispam","MAC","Research / Anti-Spam","P3","orange"],
["codes","DEE","Content / Coding","P4","purple"],
["foxchanel","FRANK","DevOps / Infrastructure","P5","red"],
["aifox","CRICKET","Tools / Task Capture","P6","yellow"]
];
const cards=document.getElementById("cards");
cards.innerHTML=bots.map(b=>`
<div class="card ${b[4]}">
<div class="top"><span class="priority">${b[3]}</span>
<span class="name">${b[1]}</span><span class="status offline" id="st-${b[0]}">CHECKING</span></div>
<div class="botid">${b[0]}</div><div class="role">${b[2]}</div>
<div class="actions">
<button class="start" data-action="start" data-bot="${b[0]}">▶ START</button>
<button class="stop" data-action="stop" data-bot="${b[0]}">■ STOP</button>
<button class="restart" data-action="restart" data-bot="${b[0]}">↻ RESTART</button>
<button class="logs" data-action="logs" data-bot="${b[0]}">▤ VIEW LOGS</button>
</div></div>`).join("");

async function refresh(){
 try{
  const r=await fetch("/api/status");
  const d=await r.json();
  document.getElementById("active").textContent=d.active;
  document.getElementById("supervisor").textContent=d.supervisor?"ONLINE":"OFFLINE";
  document.getElementById("jobs").textContent=d.supervisor?"1":"0";
  document.getElementById("ram").textContent=d.ram;
  document.getElementById("cpu").textContent=d.cpu;
  document.getElementById("battery").textContent=d.battery;
  document.getElementById("uptime").textContent=d.uptime;
  document.getElementById("updated").textContent=new Date().toLocaleTimeString();
  for(const b of d.bots){
   const el=document.getElementById("st-"+b.id);
   el.textContent=b.running?"● ONLINE":(b.manual?"● MANUALLY STOPPED":"● STOPPED");
   el.className="status "+(b.running?"online":"offline");
  }
 }catch(e){document.getElementById("supervisor").textContent="CONNECTION ERROR"}
}
async function act(action,bot){
 if(action==="stop" && !confirm("Stop "+bot+"? It will stay stopped until you start it manually."))return;
 const buttons=document.querySelectorAll("button[data-bot='"+bot+"']");
 buttons.forEach(x=>x.disabled=true);
 try{
  const r=await fetch("/api/action",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({action,bot})});
  const d=await r.json();
  if(!d.ok)alert(d.message||"Action failed");
  else if(d.output)console.log(d.output);
 }catch(e){alert("Could not reach Termux panel")}
 await new Promise(r=>setTimeout(r,700));
 await refresh();
 buttons.forEach(x=>x.disabled=false);
}
let ownerRows=[];

async function showOwners(){
 document.getElementById("modal").style.display="block";
 document.getElementById("logtitle").textContent="👑 REGISTERED GROUP OWNERS";
 document.getElementById("ownersearch").style.display="block";
 document.getElementById("ownersearch").value="";
 document.getElementById("logcontent").textContent="Loading...";
 try{
  const r=await fetch("/api/owners");
  const d=await r.json();
  if(!r.ok || d.error) throw new Error(d.error||"Request failed");
  ownerRows=d.groups||[];
  filterOwners();
 }catch(e){
  document.getElementById("logcontent").textContent="Owner list unavailable: "+e.message;
 }
}

function filterOwners(){
 const q=document.getElementById("ownersearch").value.trim().toLowerCase();
 const rows=ownerRows.filter(x=>
  String(x.username||"").toLowerCase().includes(q) ||
  String(x.title||"").toLowerCase().includes(q)
 );
 document.getElementById("logcontent").textContent =
  rows.map(x=>{
   const name=x.username
    ? (String(x.username).startsWith("@") ? x.username : "@"+x.username)
    : (x.title || "بدون نام");
   return name;
  }).join("
") || "No groups found";
}
async function showLogs(bot){
 document.getElementById("modal").style.display="block";
 document.getElementById("ownersearch").style.display="none";
 document.getElementById("logtitle").textContent=bot.toUpperCase()+" LOGS";
 document.getElementById("logcontent").textContent="Loading...";
 try{
  const r=await fetch("/api/logs?bot="+encodeURIComponent(bot));
  const d=await r.json();
  document.getElementById("logcontent").textContent=d.output||"No logs available";
 }catch(e){document.getElementById("logcontent").textContent="Log unavailable"}
}
function closeLogs(){document.getElementById("modal").style.display="none"}
cards.addEventListener("click",e=>{
 const b=e.target.closest("button[data-bot]");
 if(!b)return;
 if(b.dataset.action==="logs")showLogs(b.dataset.bot);
 else act(b.dataset.action,b.dataset.bot);
});
refresh();
setInterval(refresh,4000);
</script>
</body>
</html>
"""

class Handler(BaseHTTPRequestHandler):
    def send_data(self, data, kind="application/json; charset=utf-8"):
        raw = data.encode() if isinstance(data, str) else json.dumps(data).encode()
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        if u.path == "/":
            return self.send_data(PAGE, "text/html; charset=utf-8")

        if u.path == "/api/status":
            states = []
            for b in BOTS:
                active = subprocess.run(
                    ["tmux", "has-session", "-t", b["id"]],
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
                ).returncode == 0
                states.append({
                    "id": b["id"], "running": active,
                    "manual": os.path.exists(MANUAL + "/" + b["id"])
                })
            try:
                m = {}
                for line in open("/proc/meminfo"):
                    k, v = line.split(":", 1)
                    m[k] = int(v.strip().split()[0])
                ram = f'{(m["MemTotal"]-m["MemAvailable"])//1024}/{m["MemTotal"]//1024} MB'
            except:
                ram = "Unavailable"
            try:
                cpu = open("/proc/loadavg").read().split()[0]
            except:
                cpu = "?"
            try:
                sec = int(float(open("/proc/uptime").read().split()[0]))
                uptime = f"{sec//3600}h {(sec%3600)//60}m"
            except:
                uptime = "?"
            try:
                p = subprocess.run(["termux-battery-status"],capture_output=True,text=True,timeout=3)
                battery = str(json.loads(p.stdout).get("percentage","?"))+"%"
            except:
                battery = "Unavailable"
            sup = subprocess.run(
                ["tmux","has-session","-t","fox-supervisor"],
                stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL
            ).returncode == 0
            return self.send_data({
                "bots":states,"active":sum(x["running"] for x in states),
                "supervisor":sup,"ram":ram,"cpu":cpu,
                "battery":battery,"uptime":uptime
            })

        if u.path == "/api/owners":
            path = os.path.join(HOME, ".foxora", "config", "groups.json")
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if not isinstance(data, dict):
                    raise ValueError("Invalid groups.json format")
                rows = []
                for group_id, info in data.items():
                    if not isinstance(info, dict):
                        continue
                    rows.append({
                        "group_id": str(group_id),
                        "title": str(info.get("title") or "Unnamed group"),
                        "owner_id": str(info["owner_id"]) if info.get("owner_id") is not None else None,
                        "active": bool(info.get("active", False))
                    })
                rows.sort(key=lambda x: x["title"].lower())
                return self.send_data({"groups": rows, "total": len(rows)})
            except Exception as e:
                return self.send_data({"error": str(e), "groups": []})

        if u.path == "/api/logs":
            bot = urllib.parse.parse_qs(u.query).get("bot", [""])[0]
            if bot not in [b["id"] for b in BOTS]:
                return self.send_data({"output":"Unknown bot"})
            if not subprocess.run(["tmux","has-session","-t",bot],
                    stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode == 0:
                return self.send_data({"output":"Bot is stopped; no live session."})
            p = subprocess.run(["tmux","capture-pane","-pt",bot,"-S","-50"],
                               capture_output=True,text=True)
            return self.send_data({"output":p.stdout or p.stderr})
        self.send_error(404)

    def do_POST(self):
        if self.headers.get("Origin") not in (
            "http://127.0.0.1:8765", "http://localhost:8765"
        ):
            return self.send_error(403)
        if self.path != "/api/action":
            return self.send_error(404)
        try:
            data = json.loads(self.rfile.read(int(self.headers.get("Content-Length",0))))
            action, bot = data.get("action"), data.get("bot")
            if action not in ("start","stop","restart") or bot not in [b["id"] for b in BOTS]:
                return self.send_data({"ok":False,"message":"Invalid request"})
            p = subprocess.run([MANAGE, action, bot],capture_output=True,text=True,timeout=20)
            return self.send_data({"ok":p.returncode==0,"output":p.stdout,"message":p.stderr})
        except Exception as e:
            return self.send_data({"ok":False,"message":str(e)})

    def log_message(self, *args):
        pass

print("FOX WEB PANEL: http://127.0.0.1:8765")
ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
