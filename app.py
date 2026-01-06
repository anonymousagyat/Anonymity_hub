import flask
from flask import Flask, request, render_template_string, session, redirect, url_for, jsonify
from pyngrok import ngrok, conf
from werkzeug.utils import secure_filename
import subprocess
import os
import psutil
import time
import sys

app = Flask(__name__)
app.secret_key = "PROJECT_HUB_SECURE_KEY"

# --- CONFIGURATION ---
NGROK_TOKEN = "36cVECovEVQOJAJyjn3ntXZcI4W_5gkYPooUEzR3VqWEHEwsf"
STATIC_DOMAIN = "merrill-uncondemned-tobie.ngrok-free.dev"
USER_NAME = "anonymous"
USER_PASS = "parth181010-ano"
VAULT_PASS = "parth181010-ano"
UPLOAD_FOLDER = r"C:\Users\Renu\Documents\Project_Command_Hub\Data"

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
# ---------------------

CLI_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Anonymity Hub | Phantom Live</title>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <link href="https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg: #050505;
            --panel: rgba(20, 20, 20, 0.6);
            --border: rgba(255, 255, 255, 0.1);
            --text-main: #e0e0e0;
            --text-muted: #666;
            --accent: #ffffff;
            --indicator-good: #33ff00;
            --indicator-warn: #ffaa00;
        }

        * { box-sizing: border-box; }

        body {
            margin: 0;
            background-color: var(--bg);
            color: var(--text-main);
            font-family: 'Space Mono', monospace;
            height: 100vh;
            overflow: hidden;
            position: relative;
        }

        /* Canvas Background */
        #bg-canvas {
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            z-index: 0;
            opacity: 0.3; /* Subtle */
        }

        /* Main Interface Layer */
        #interface {
            position: relative;
            z-index: 1;
            display: flex;
            flex-direction: column;
            height: 100%;
            background: linear-gradient(to bottom, rgba(5,5,5,0.8) 0%, rgba(5,5,5,0.2) 100%);
        }

        /* Top Bar: Brand & Time */
        header {
            padding: 15px 30px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 1px solid var(--border);
            background: var(--panel);
            backdrop-filter: blur(5px);
        }

        .brand { 
            font-weight: 700; 
            letter-spacing: 2px; 
            text-transform: uppercase; 
            font-size: 14px;
        }

        .clock {
            font-size: 12px;
            color: var(--text-muted);
        }

        /* Telemetry Bar */
        #telemetry {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            padding: 10px 30px;
            border-bottom: 1px solid var(--border);
            background: rgba(10, 10, 10, 0.8);
            font-size: 11px;
            gap: 20px;
        }

        .stat-module {
            display: flex;
            flex-direction: column;
            gap: 5px;
        }

        .stat-label { color: var(--text-muted); text-transform: uppercase; font-size: 9px; letter-spacing: 1px; }
        .stat-val { font-weight: bold; display: flex; justify-content: space-between; }
        
        .progress-track {
            height: 2px;
            background: #222;
            width: 100%;
            margin-top: 2px;
            position: relative;
        }
        .progress-fill {
            height: 100%;
            background: var(--text-main);
            width: 0%;
            transition: width 0.5s ease;
        }

        /* Input Deck (Top) */
        .input-deck {
            padding: 20px 30px;
            border-bottom: 1px solid var(--border);
            background: rgba(255, 255, 255, 0.02);
        }
        
        .input-wrapper {
            display: flex;
            align-items: center;
        }
        
        .prompt { margin-right: 15px; color: var(--text-muted); font-weight: bold; }
        
        input {
            width: 100%;
            background: transparent;
            border: none;
            color: var(--text-main);
            font-family: inherit;
            font-size: 16px;
            outline: none;
        }
        input::placeholder { color: #333; }

        /* Logs Area */
        #terminal {
            flex-grow: 1;
            padding: 20px 30px;
            overflow-y: auto;
            font-size: 13px;
            line-height: 1.6;
        }

        .log { margin-bottom: 6px; display: flex; }
        .log .ts { width: 70px; color: #444; font-size: 10px; padding-top: 2px; }
        .log .msg { color: #aaa; }
        .log .msg.sys { color: #666; font-style: italic; }

        /* Upload Btn (integrated) */
        .upload-mod {
            text-align: right;
            cursor: pointer;
        }
        .upload-mod:hover .stat-val { color: #fff; }

    </style>
</head>
<body>
    <canvas id="bg-canvas"></canvas>

    <div id="interface">
        <header>
            <div class="brand">Anonymity Hub</div>
            <div class="clock" id="sys-clock">00:00:00 UTC</div>
        </header>

        <div id="telemetry">
            <div class="stat-module">
                <div class="stat-label">CPU Load</div>
                <div class="stat-val"><span id="cpu-txt">0%</span></div>
                <div class="progress-track"><div class="progress-fill" id="cpu-bar"></div></div>
            </div>
            <div class="stat-module">
                <div class="stat-label">Memory</div>
                <div class="stat-val"><span id="mem-txt">0%</span></div>
                <div class="progress-track"><div class="progress-fill" id="mem-bar"></div></div>
            </div>
            <div class="stat-module">
                <div class="stat-label">Network</div>
                <div class="stat-val"><span>TLSv1.3</span> <span style="color:#3f3">CONNECTED</span></div>
                <div class="progress-track"><div class="progress-fill" style="width: 100%; background: #333;"></div></div>
            </div>
            <div class="stat-module upload-mod">
                <label for="up" style="cursor: pointer;">
                    <div class="stat-label">Data Ingestion</div>
                    <div class="stat-val"><span>UPLOAD PAYLOAD</span> <span>[+]</span></div>
                    <div class="progress-track"><div class="progress-fill" style="width: 0;"></div></div>
                </label>
                <input type="file" id="up" style="display:none;">
            </div>
        </div>

        <div class="input-deck">
            <div class="input-wrapper">
                <span class="prompt">>></span>
                <input type="text" placeholder="Awaiting directive..." autofocus>
            </div>
        </div>

        <div id="terminal">
            <div class="log"><div class="ts">SYS</div><div class="msg sys">Live environment visualization loaded.</div></div>
            <div class="log"><div class="ts">MON</div><div class="msg sys">Telemetry stream active.</div></div>
            <div class="log"><div class="ts">HUB</div><div class="msg">Welcome back, Sir.</div></div>    
        </div>
    </div>

    <script>
        // --- LIVE BACKGROUND (The "Phantom" Network) ---
        const canvas = document.getElementById("bg-canvas");
        const ctx = canvas.getContext("2d");
        let width, height;

        function resize() {
            width = canvas.width = window.innerWidth;
            height = canvas.height = window.innerHeight;
        }
        window.addEventListener("resize", resize);
        resize();

        const nodes = [];
        const NODE_COUNT = 60;
        const CONNECT_DIST = 150;

        class Node {
            constructor() {
                this.x = Math.random() * width;
                this.y = Math.random() * height;
                this.vx = (Math.random() - 0.5) * 0.5;
                this.vy = (Math.random() - 0.5) * 0.5;
            }
            update() {
                this.x += this.vx;
                this.y += this.vy;
                if(this.x < 0 || this.x > width) this.vx *= -1;
                if(this.y < 0 || this.y > height) this.vy *= -1;
            }
            draw() {
                ctx.fillStyle = "rgba(255, 255, 255, 0.5)";
                ctx.beginPath();
                ctx.arc(this.x, this.y, 1.5, 0, Math.PI * 2);
                ctx.fill();
            }
        }

        for(let i=0; i<NODE_COUNT; i++) nodes.push(new Node());

        function animate() {
            ctx.clearRect(0, 0, width, height);

            // Draw connections first
            ctx.strokeStyle = "rgba(255, 255, 255, 0.05)";
            ctx.lineWidth = 1;
            for(let i=0; i<nodes.length; i++) {
                for(let j=i+1; j<nodes.length; j++) {
                    const dx = nodes[i].x - nodes[j].x;
                    const dy = nodes[i].y - nodes[j].y;
                    const dist = Math.sqrt(dx*dx + dy*dy);
                    if(dist < CONNECT_DIST) {
                        ctx.beginPath();
                        ctx.moveTo(nodes[i].x, nodes[i].y);
                        ctx.lineTo(nodes[j].x, nodes[j].y);
                        ctx.stroke();
                    }
                }
            }

            // Draw nodes
            nodes.forEach(node => {
                node.update();
                node.draw();
            });

            requestAnimationFrame(animate);
        }
        animate();


        // --- CORE FUNCTIONALITY ---
        const input = document.querySelector(".input-wrapper input");
        const terminal = document.getElementById("terminal");
        let jarvisMode = false;

        // Telemetry with Real Data
        function updateStats() {
            // Clock
            const now = new Date();
            const clockEl = document.getElementById("sys-clock");
            if (clockEl) {
                clockEl.innerText = now.toISOString().replace("T", " ").split(".")[0] + " UTC";
            }

            // Fetch Real Stats
            fetch("/status_info?t=" + new Date().getTime())
                .then(res => res.json())
                .then(data => {
                    const cpu = (data.cpu !== undefined ? data.cpu : 0);
                    const mem = (data.mem !== undefined ? data.mem : 0);
                    
                    document.getElementById("cpu-txt").innerText = cpu + "%";
                    document.getElementById("cpu-bar").style.width = cpu + "%";
                    
                    document.getElementById("mem-txt").innerText = mem + "%";
                    document.getElementById("mem-bar").style.width = mem + "%";
                })
                .catch(err => {
                    // console.log("Telemetry Error");
                });
        }
        setInterval(updateStats, 2000); // 2s interval
        updateStats();

        // Upload Handler
        document.getElementById("up").addEventListener("change", function() {
            if (this.files.length > 0) {
                const file = this.files[0];
                const formData = new FormData();
                formData.append("file", file);

                addLog("SYS", "Uploading payload: " + file.name + "...", "sys");

                fetch("/upload", {
                    method: "POST",
                    body: formData
                })
                .then(res => res.json())
                .then(data => {
                    addLog("SYS", data.output, "sys");
                })
                .catch(err => {
                    addLog("ERR", "Upload Failed: " + err, "sys");
                });

                this.value = "";
            }
        });

        // Command Handling
        input.addEventListener("keypress", (e) => {
            if (e.key === "Enter") {
                const cmd = input.value.trim();
                if (!cmd) return;
                input.value = "";

                addLog("USR", (jarvisMode ? "JARVIS " : "") + ">> " + cmd, "user");

                if (!jarvisMode && cmd.toLowerCase() === "jarvis") {
                    jarvisMode = true;
                    addLog("HUB", "Jarvis Protocol Engaged. Direct interface active. Type 'exit' to disengage.", "sys");
                    return;
                }

                if (jarvisMode && cmd.toLowerCase() === "exit") {
                    jarvisMode = false;
                    addLog("HUB", "Jarvis Protocol Disengaged.", "sys");
                    return;
                }

                let finalCmd = cmd;
                if (jarvisMode) {
                    finalCmd = "jarvis " + cmd;
                }

                processCommand(finalCmd);
            }
        });

        function processCommand(cmd) {
            fetch("/execute", {
                method: "POST",
                headers: {"Content-Type": "application/json"},
                body: JSON.stringify({command: cmd})
            })
            .then(res => res.json())
            .then(data => {
                let isJarvisResp = cmd.toLowerCase().startsWith("jarvis");
                addLog(isJarvisResp ? "AI" : "SYS", data.output, isJarvisResp ? "msg" : "sys");
            })
            .catch(err => {
                addLog("ERR", "Communication Error: " + err, "sys");
            });
        }

        function addLog(tsText, msgText, typeClass) {
            const row = document.createElement("div");
            row.className = "log";
            
            const ts = document.createElement("div");
            ts.className = "ts";
            ts.innerText = tsText;
            
            const msg = document.createElement("div");
            msg.className = "msg " + (typeClass || "");
            msg.innerText = msgText;
            
            row.appendChild(ts);
            row.appendChild(msg);
            
            terminal.appendChild(row);
            terminal.scrollTop = terminal.scrollHeight;
        }

    </script>
</body>
</html>
"""

LOGIN_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Anonymity Hub | Access Control</title>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta charset="UTF-8">
    <link href="https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg: #050505;
            --text-main: #e0e0e0;
            --text-muted: #555;
            --accent: #ffffff;
            --border: rgba(255, 255, 255, 0.1);
        }

        * { box-sizing: border-box; }

        body {
            margin: 0;
            background-color: var(--bg);
            color: var(--text-main);
            font-family: 'Space Mono', monospace;
            height: 100vh;
            overflow: hidden;
            display: flex;
            align-items: center;
            justify-content: center;
            position: relative;
        }

        /* Background Layer */
        #bg-canvas {
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            z-index: 0;
            opacity: 0.4;
        }

        /* Login Card */
        .access-card {
            position: relative;
            z-index: 10;
            width: 350px;
            padding: 40px;
            background: rgba(10, 10, 10, 0.6);
            backdrop-filter: blur(10px);
            border: 1px solid var(--border);
            box-shadow: 0 0 30px rgba(0,0,0,0.8);
            display: flex;
            flex-direction: column;
            gap: 20px;
        }

        .header {
            text-align: center;
            margin-bottom: 20px;
        }

        .title {
            font-size: 14px;
            font-weight: 400; /* No longer bold */
            letter-spacing: 2px;
            text-transform: uppercase;
            margin-bottom: 2px;
        }

        .sub-brand {
            font-size: 10px;
            color: var(--text-muted);
            margin-bottom: 10px;
            letter-spacing: 1px;
        }

        .subtitle {
            font-size: 9px;
            color: #333;
            letter-spacing: 1px;
            text-transform: uppercase;
        }

        /* Inputs */
        .input-group {
            position: relative;
        }

        input {
            width: 100%;
            background: transparent;
            border: none;
            border-bottom: 1px solid var(--border);
            padding: 10px 0;
            color: var(--text-main);
            font-family: inherit;
            font-size: 14px;
            outline: none;
            transition: border-color 0.3s;
        }

        input:focus {
            border-bottom-color: var(--accent);
        }

        input::placeholder {
            color: #333;
            font-size: 11px;
            text-transform: uppercase;
        }

        /* Button */
        button {
            background: transparent;
            color: var(--text-main);
            border: 1px solid var(--border);
            padding: 12px;
            font-family: inherit;
            font-size: 12px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 2px;
            cursor: pointer;
            transition: all 0.3s;
            margin-top: 20px;
        }

        button:hover {
            background: var(--text-main);
            color: var(--bg);
        }

        /* Status Line */
        .status-line {
            position: absolute;
            bottom: -30px;
            left: 0;
            width: 100%;
            text-align: center;
            font-size: 9px;
            color: var(--text-muted);
        }

    </style>
</head>
<body>
    <canvas id="bg-canvas"></canvas>

    <div class="access-card">
        <div class="header">
            <div class="title">Anonymity Hub</div>
            <div class="sub-brand">By Anonymous/अज्ञात</div>
            <div class="subtitle">Secure Gateway // TLS 1.3</div>
        </div>

        <form method="POST">
            <div class="input-group">
                <input type="text" name="username" placeholder="Username" required autocomplete="off">   
            </div>
            <div class="input-group">
                <input type="password" name="password" placeholder="Password" required>
            </div>
            <button type="submit">LOGIN</button>
        </form>

        <div class="status-line">SYSTEM LOCKED. AUTHORIZED PERSONNEL ONLY.</div>
    </div>

    <script>
        // --- SHARED BACKGROUND EFFECT ---
        const canvas = document.getElementById(''bg-canvas'');
        const ctx = canvas.getContext(''2d'');
        let width, height;

        function resize() {
            width = canvas.width = window.innerWidth;
            height = canvas.height = window.innerHeight;
        }
        window.addEventListener(''resize'', resize);
        resize();

        const nodes = [];
        const NODE_COUNT = 40;
        const CONNECT_DIST = 150;

        class Node {
            constructor() {
                this.x = Math.random() * width;
                this.y = Math.random() * height;
                this.vx = (Math.random() - 0.5) * 0.3;
                this.vy = (Math.random() - 0.5) * 0.3;
            }
            update() {
                this.x += this.vx;
                this.y += this.vy;
                if(this.x < 0 || this.x > width) this.vx *= -1;
                if(this.y < 0 || this.y > height) this.vy *= -1;
            }
            draw() {
                ctx.fillStyle = ''rgba(255, 255, 255, 0.4)'';
                ctx.beginPath();
                ctx.arc(this.x, this.y, 1.5, 0, Math.PI * 2);
                ctx.fill();
            }
        }

        for(let i=0; i<NODE_COUNT; i++) nodes.push(new Node());

        function animate() {
            ctx.clearRect(0, 0, width, height);
            ctx.strokeStyle = ''rgba(255, 255, 255, 0.04)'';
            ctx.lineWidth = 1;
            for(let i=0; i<nodes.length; i++) {
                for(let j=i+1; j<nodes.length; j++) {
                    const dx = nodes[i].x - nodes[j].x;
                    const dy = nodes[i].y - nodes[j].y;
                    const dist = Math.sqrt(dx*dx + dy*dy);
                    if(dist < CONNECT_DIST) {
                        ctx.beginPath();
                        ctx.moveTo(nodes[i].x, nodes[i].y);
                        ctx.lineTo(nodes[j].x, nodes[j].y);
                        ctx.stroke();
                    }
                }
            }
            nodes.forEach(node => { node.update(); node.draw(); });
            requestAnimationFrame(animate);
        }
        animate();
    </script>
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if request.form.get("username") == USER_NAME and request.form.get("password") == USER_PASS:      
            session["logged_in"] = True
            return redirect(url_for("cli"))
    return render_template_string(LOGIN_HTML)

@app.route("/cli")
def cli():
    if not session.get("logged_in"): return redirect(url_for("login"))
    return render_template_string(CLI_HTML)

@app.route("/status_info")
def status_info():
    if not session.get("logged_in"):
        return jsonify({"cpu": 0, "mem": 0, "bat": "AUTH?"})

    try:
        cpu = psutil.cpu_percent(interval=0.1)
        mem = psutil.virtual_memory().percent

        battery = psutil.sensors_battery()
        bat_str = "AC"
        if battery:
            bat_str = f"{int(battery.percent)}%"
            if battery.power_plugged:
                bat_str += " (CHG)"

        return jsonify({
            "cpu": cpu,
            "mem": mem,
            "bat": bat_str
        })
    except Exception as e:
        return jsonify({"cpu": 0, "mem": 0, "bat": "ERR"})

@app.route("/upload", methods=["POST"])
def upload_file():
    if not session.get("logged_in"): return jsonify({"output": "Unauthorized"})
    
    if "file" not in request.files:
        return jsonify({"output": "No file part"})
    
    file = request.files["file"]
    if file.filename == "":
        return jsonify({"output": "No selected file"})
        
    if file:
        filename = secure_filename(file.filename)
        save_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        try:
            file.save(save_path)
            return jsonify({"output": f"SUCCESS: {filename} saved to secure storage."})
        except Exception as e:
            return jsonify({"output": f"UPLOAD ERROR: {str(e)}"})

@app.route("/execute", methods=["POST"])
def execute():
    if not session.get("logged_in"): return jsonify({"output": "Unauthorized"})
    cmd_text = request.json.get("command", "").strip()

    lower_cmd = cmd_text.lower()

    if lower_cmd == "cls" or lower_cmd == "clear":
        return jsonify({"output": ""})

    if lower_cmd == "status":
        cpu = psutil.cpu_percent(interval=0.1)
        mem = psutil.virtual_memory().percent
        return jsonify({"output": f"SYSTEM STATUS:\nCPU: {cpu}%\nRAM: {mem}%\nSTATUS: ONLINE"})
        
    if lower_cmd == "help":
        help_text = "AVAILABLE DIRECTIVES:\n"
        help_text += " - jarvis  : Engage Jarvis AI Protocol\n"
        help_text += " - status  : System Pulse Check\n"
        help_text += " - vault   : Access Secure Storage\n"
        help_text += " - lock    : Instant Workstation Lockdown\n"
        help_text += " - cls     : Clear Terminal\n"
        return jsonify({"output": help_text})

    if lower_cmd.startswith("jarvis"):
        prompt = cmd_text[6:].strip()
        if not prompt:
            return jsonify({"output": "Jarvis awaiting input..."})
        try:
            script_path = os.path.join(os.path.dirname(__file__), "..", "Scripts", "bridge.py")
            output = subprocess.check_output([sys.executable, script_path, prompt], stderr=subprocess.STDOUT).decode()
            return jsonify({"output": output.strip()})
        except subprocess.CalledProcessError as e:
            return jsonify({"output": f"Jarvis Error: {e.output.decode()}"})
        except Exception as e:
            return jsonify({"output": f"System Error: {str(e)}"})

    if lower_cmd == "vault":
        return jsonify({"output": "VAULT ACCESS GRANTED.\nLocation: ../Media"})

    if lower_cmd == "lock":
        subprocess.Popen("rundll32.exe user32.dll,LockWorkStation", shell=True)
        return jsonify({"output": "INITIATING LOCKDOWN..."})

    return jsonify({"output": f"Command not recognized: {cmd_text}"})

if __name__ == "__main__":
    try:
        ngrok.kill()
        tunnel = ngrok.connect(8080, "http", domain=STATIC_DOMAIN)
    except: pass
    app.run(port=8080)
