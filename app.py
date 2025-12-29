from flask import Flask, render_template_string, request, Response, stream_with_context, jsonify
import yt_dlp
import os
import time

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'sami_titan_v6_cyber_2026')

# --- TITAN V6 UNIVERSAL ENGINE CONFIG ---
YDL_OPTIONS_BASE = {
    'quiet': True,
    'no_warnings': True,
    'noplaylist': True,
    'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'referer': 'https://www.google.com/',
    'ignoreerrors': True,
    'no_check_certificate': True,
}

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Sami Titan | Universal V6</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link href="https://fonts.googleapis.com/icon?family=Material+Icons+Round" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css">
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;500;800&display=swap');
        :root { --primary: #c084fc; --accent: #f472b6; }
        body { 
            background: #020617; font-family: 'Outfit', sans-serif; color: #ffffff;
            background-image: radial-gradient(circle at 0% 0%, rgba(192, 132, 252, 0.15) 0%, transparent 35%),
                              radial-gradient(circle at 100% 100%, rgba(244, 114, 182, 0.15) 0%, transparent 35%);
            min-height: 100vh; display: flex; align-items: center; justify-content: center; overflow-x: hidden; padding: 20px;
        }
        @keyframes float { 0%, 100% { transform: translateY(0px) rotate(0deg); } 50% { transform: translateY(-10px) rotate(1deg); } }
        .cyber-card {
            background: rgba(15, 23, 42, 0.6); border: 2px solid rgba(255, 255, 255, 0.05);
            backdrop-filter: blur(25px); border-radius: 40px; box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5);
            width: 100%; max-width: 450px; animation: float 5s ease-in-out infinite; position: relative;
        }
        .card-glow { position: absolute; inset: -2px; background: linear-gradient(45deg, var(--primary), var(--accent), var(--primary)); z-index: -1; border-radius: 42px; opacity: 0.3; filter: blur(10px); }
        .btn-cute { background: linear-gradient(135deg, #8b5cf6, #ec4899); transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275); border: none; }
        .btn-cute:hover { transform: scale(1.05) rotate(-1deg); box-shadow: 0 0 25px rgba(236, 72, 153, 0.4); }
        
        /* Input Icon Logic */
        .input-container { position: relative; }
        .site-icon {
            position: absolute; left: 20px; top: 50%; transform: translateY(-50%);
            font-size: 1.2rem; color: var(--primary); transition: all 0.3s ease;
            filter: drop-shadow(0 0 5px var(--primary));
        }
        .neon-input { 
            background: rgba(15, 23, 42, 0.8); border: 2px solid rgba(255, 255, 255, 0.05); 
            transition: 0.3s; padding-left: 55px !important;
        }
        .neon-input:focus { border-color: var(--primary); box-shadow: 0 0 15px rgba(192, 132, 252, 0.2); background: rgba(30, 41, 59, 0.8); }

        .custom-loader { width: 50px; height: 50px; border-radius: 50%; background: conic-gradient(#0000 10%, var(--primary)); -webkit-mask: radial-gradient(farthest-side, #0000 calc(100% - 8px), #000 0); animation: s3 1s infinite linear; }
        @keyframes s3 { 100% { transform: rotate(1turn); } }
        .page-transition { animation: fadeInScale 0.6s cubic-bezier(0.4, 0, 0.2, 1); }
        @keyframes fadeInScale { from { opacity: 0; transform: scale(0.95) translateY(10px); } to { opacity: 1; transform: scale(1) translateY(0); } }
    </style>
</head>
<body>
    <div class="w-full flex flex-col items-center gap-6">
        <div class="text-center space-y-2 page-transition">
            <h1 class="text-5xl md:text-6xl font-black italic tracking-tighter text-white drop-shadow-lg">SAMI<span class="text-pink-500">TITAN</span></h1>
            <div class="flex items-center justify-center gap-2">
                <span class="h-1.5 w-1.5 rounded-full bg-pink-500 animate-ping"></span>
                <span class="text-[10px] uppercase font-bold tracking-[0.4em] text-pink-300/80">Universal Engine V6</span>
            </div>
        </div>

        <div class="cyber-card p-8 md:p-10">
            <div class="card-glow"></div>
            
            <div id="mainUI" class="space-y-6 page-transition">
                <div class="space-y-3">
                    <label class="text-xs font-bold text-pink-300/60 uppercase tracking-widest ml-1 flex items-center gap-2">
                        <span class="material-icons-round text-sm">sensors</span> Detection Active
                    </label>
                    <div class="input-container">
                        <i id="dynamicIcon" class="fa-solid fa-link site-icon"></i>
                        <input type="text" id="userInput" oninput="detectSite(this.value)" placeholder="Paste any link..." class="neon-input w-full p-5 rounded-3xl outline-none text-white text-sm">
                    </div>
                </div>
                <button onclick="fetchPreview()" class="btn-cute w-full py-5 rounded-3xl font-bold flex items-center justify-center gap-3 text-white">
                    <span>INITIALIZE TITAN</span><span class="material-icons-round animate-bounce">rocket_launch</span>
                </button>
            </div>

            <div id="loading" class="hidden py-12 text-center space-y-6">
                <div class="custom-loader mx-auto"></div>
                <p class="text-xs font-bold text-pink-300 animate-pulse tracking-widest uppercase">Bypassing Firewalls...</p>
            </div>

            <div id="previewBox" class="hidden space-y-6 page-transition">
                <div class="relative rounded-[30px] overflow-hidden border-2 border-white/5 group shadow-2xl">
                    <img id="thumb" src="" class="w-full h-48 object-cover">
                    <div class="absolute inset-0 bg-gradient-to-t from-slate-900 via-transparent flex items-end p-5">
                        <p id="title" class="text-sm font-bold truncate pr-4"></p>
                    </div>
                </div>
                <form action="/download" method="POST" class="space-y-4">
                    <input type="hidden" name="url" id="formUrl">
                    <div class="grid grid-cols-2 gap-3">
                        <select name="mode" onchange="updateQualities(this.value)" class="neon-input w-full p-4 rounded-2xl text-xs font-bold outline-none cursor-pointer" style="padding-left: 15px !important;">
                            <option value="video">🎬 Video</option>
                            <option value="audio">🎵 Audio</option>
                        </select>
                        <select name="quality" id="qualitySelector" class="neon-input w-full p-4 rounded-2xl text-xs font-bold outline-none text-pink-400 cursor-pointer" style="padding-left: 15px !important;"></select>
                    </div>
                    <button type="submit" class="btn-cute w-full py-5 rounded-3xl font-bold uppercase tracking-widest text-xs shadow-lg">Download Now</button>
                </form>
                <button onclick="resetSearch()" class="w-full text-[10px] font-bold text-slate-500 hover:text-pink-400 transition-all uppercase tracking-widest">← New Task</button>
            </div>
        </div>
        <p class="text-[9px] text-slate-600 font-bold uppercase tracking-[0.3em]">Sami Downloader &bull; Universal Edition</p>
    </div>

    <script>
        function detectSite(url) {
            const icon = document.getElementById('dynamicIcon');
            icon.className = 'site-icon fa-solid '; // Reset classes
            
            if (url.includes('youtube.com') || url.includes('youtu.be')) {
                icon.className += 'fa-brands fa-youtube text-red-500';
            } else if (url.includes('facebook.com') || url.includes('fb.watch')) {
                icon.className += 'fa-brands fa-facebook text-blue-500';
            } else if (url.includes('instagram.com')) {
                icon.className += 'fa-brands fa-instagram text-pink-500';
            } else if (url.includes('tiktok.com')) {
                icon.className += 'fa-brands fa-tiktok text-white';
            } else if (url.includes('twitter.com') || url.includes('x.com')) {
                icon.className += 'fa-brands fa-x-twitter text-slate-200';
            } else if (url.includes('pornhub.com')) {
                icon.className += 'fa-solid fa-circle-play text-orange-500';
            } else if (url.length > 5) {
                icon.className += 'fa-solid fa-globe text-cyan-400';
            } else {
                icon.className += 'fa-solid fa-link';
            }
        }

        const videoQualities = [{label: 'Best Quality', val: 'best'}, {label: '720p HD', val: '720'}, {label: '480p SD', val: '480'}];
        const audioQualities = [{label: 'High MP3', val: '320'}];

        function updateQualities(mode) {
            const sel = document.getElementById('qualitySelector');
            sel.innerHTML = '';
            const list = mode === 'video' ? videoQualities : audioQualities;
            list.forEach(q => { sel.innerHTML += `<option value="${q.val}">${q.label}</option>`; });
        }

        async function fetchPreview() {
            const input = document.getElementById('userInput').value;
            if(!input) return;
            document.getElementById('mainUI').classList.add('hidden');
            document.getElementById('loading').classList.remove('hidden');

            try {
                const response = await fetch('/get-info', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/x-www-form-urlencoded'},
                    body: `query=${encodeURIComponent(input)}`
                });
                const data = await response.json();
                if(data.success) {
                    document.getElementById('thumb').src = data.thumbnail || 'https://via.placeholder.com/400x200?text=Titan+Ready';
                    document.getElementById('title').innerText = data.title;
                    document.getElementById('formUrl').value = data.url;
                    updateQualities('video');
                    document.getElementById('loading').classList.add('hidden');
                    document.getElementById('previewBox').classList.remove('hidden');
                } else { throw new Error(); }
            } catch (e) {
                alert("Core Link Failure! Railway par deploy karein block sites chalanay k liye.");
                resetSearch();
            }
        }

        function resetSearch() {
            document.getElementById('previewBox').classList.add('hidden');
            document.getElementById('loading').classList.add('hidden');
            document.getElementById('mainUI').classList.remove('hidden');
            document.getElementById('userInput').value = "";
            detectSite(""); // Reset icon
        }
    </script>
</body>
</html>
"""

# ... (Baqi Python code bilkul wahi rahe ga jo pehle tha)
@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/get-info', methods=['POST'])
def get_info():
    query = request.form.get('query')
    try:
        with yt_dlp.YoutubeDL(YDL_OPTIONS_BASE) as ydl:
            info = ydl.extract_info(query, download=False)
            return jsonify({
                'success': True,
                'title': info.get('title', 'Titan Media'),
                'thumbnail': info.get('thumbnail', ''),
                'url': query
            })
    except: return jsonify({'success': False})

@app.route('/download', methods=['POST'])
def download():
    url = request.form.get('url')
    mode = request.form.get('mode')
    quality = request.form.get('quality')
    if mode == "video":
        fmt = f"bestvideo[height<={quality}][ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best"
        ext = "mp4"
    else:
        fmt = "bestaudio/best"
        ext = "mp3"
    try:
        with yt_dlp.YoutubeDL({**YDL_OPTIONS_BASE, 'format': fmt}) as ydl:
            info = ydl.extract_info(url, download=False)
            stream_url = info.get('url')
            def generate():
                with ydl.urlopen(stream_url) as s:
                    while True:
                        chunk = s.read(1024 * 512)
                        if not chunk: break
                        yield chunk
            filename = f"SamiTitan_{int(time.time())}.{ext}"
            return Response(stream_with_context(generate()), 
                            mimetype="application/octet-stream",
                            headers={"Content-Disposition": f"attachment; filename={filename}"})
    except Exception as e: return f"Error: {str(e)}", 500

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)