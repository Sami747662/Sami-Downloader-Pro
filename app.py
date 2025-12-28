from flask import Flask, render_template_string, request, send_file, after_this_request
import yt_dlp
import os
import threading
import time

app = Flask(__name__)

# Portfolio Name: Sami Downloader
# Advanced Configuration
DOWNLOAD_FOLDER = 'downloads'
if not os.path.exists(DOWNLOAD_FOLDER):
    os.makedirs(DOWNLOAD_FOLDER)

# --- Sami Downloader Hyper UI ---
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>Sami Downloader Ultimate</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link href="https://fonts.googleapis.com/icon?family=Material+Icons" rel="stylesheet">
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;500;700&display=swap');
        
        :root { --accent: #38bdf8; --bg: #020617; }
        
        body { 
            background: var(--bg);
            background-image: 
                radial-gradient(at 0% 0%, rgba(56, 189, 248, 0.1) 0, transparent 40%),
                radial-gradient(at 100% 100%, rgba(29, 78, 216, 0.1) 0, transparent 40%);
            min-height: 100vh;
            color: white;
            font-family: 'Space Grotesk', sans-serif;
            display: flex; align-items: center; justify-content: center;
        }

        .premium-card {
            background: rgba(15, 23, 42, 0.6);
            backdrop-filter: blur(30px) saturate(180%);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 3rem;
            transition: all 0.5s cubic-bezier(0.4, 0, 0.2, 1);
        }

        .input-box {
            background: rgba(0, 0, 0, 0.4);
            border: 1px solid rgba(255, 255, 255, 0.05);
            transition: all 0.3s ease;
        }

        .input-box:focus-within {
            border-color: var(--accent);
            box-shadow: 0 0 20px rgba(56, 189, 248, 0.15);
        }

        .shimmer {
            background: linear-gradient(90deg, transparent, rgba(255,255,255,0.05), transparent);
            background-size: 200% 100%;
            animation: shimmer 2s infinite;
        }
        @keyframes shimmer { 0% { background-position: -200% 0; } 100% { background-position: 200% 0; } }

        .progress-bar {
            height: 4px;
            width: 0%;
            background: var(--accent);
            border-radius: 2px;
            transition: width 0.4s ease;
        }
    </style>
</head>
<body class="p-4">

    <div class="premium-card w-full max-w-lg p-8 sm:p-12 shadow-[0_32px_64px_-12px_rgba(0,0,0,0.8)] relative overflow-hidden">
        <div class="absolute -top-10 -left-10 w-32 h-32 bg-sky-500/10 blur-[50px] rounded-full"></div>

        <div class="relative z-10">
            <div class="text-center mb-10">
                <div class="inline-block p-1 bg-gradient-to-tr from-sky-500 to-blue-600 rounded-[2rem] mb-6 shadow-lg shadow-sky-500/20">
                    <div class="bg-slate-950 rounded-[1.9rem] p-5">
                        <span class="material-icons text-sky-400 text-5xl">install_mobile</span>
                    </div>
                </div>
                <h1 class="text-4xl font-bold tracking-tighter uppercase italic">Sami <span class="text-sky-400">Ultimate</span></h1>
                <div class="flex justify-center gap-2 mt-2">
                    <span class="h-1 w-8 bg-sky-500 rounded-full"></span>
                    <span class="h-1 w-2 bg-sky-800 rounded-full"></span>
                </div>
            </div>

            <form id="masterForm" method="POST" action="/download" class="space-y-5">
                <div class="input-box flex items-center rounded-2xl p-4 overflow-hidden">
                    <span class="material-icons text-slate-500 mr-4" id="p-icon">link</span>
                    <input type="text" name="url" id="urlInput" placeholder="Enter media URL..." required
                        class="w-full bg-transparent border-none text-white focus:outline-none text-lg placeholder:text-slate-700">
                </div>

                <div class="grid grid-cols-2 gap-4">
                    <div class="input-box p-4 rounded-2xl">
                        <label class="text-[10px] uppercase font-bold text-slate-500 block mb-2 tracking-widest">Type</label>
                        <select name="mode" class="w-full bg-transparent focus:outline-none font-medium cursor-pointer">
                            <option value="mp4">🎬 MP4 Video</option>
                            <option value="mp3">🎵 MP3 Audio</option>
                        </select>
                    </div>
                    <div class="input-box p-4 rounded-2xl">
                        <label class="text-[10px] uppercase font-bold text-slate-500 block mb-2 tracking-widest">Res</label>
                        <select name="quality" class="w-full bg-transparent focus:outline-none font-medium cursor-pointer">
                            <option value="1080">1080p Ultra</option>
                            <option value="720">720p High</option>
                            <option value="480">480p Basic</option>
                        </select>
                    </div>
                </div>

                <button type="submit" id="dlBtn" class="w-full bg-sky-500 hover:bg-sky-400 text-slate-950 font-black py-5 rounded-2xl transition-all shadow-xl shadow-sky-500/10 flex items-center justify-center gap-3 active:scale-95 group">
                    <span>INITIALIZE EXTRACTION</span>
                    <span class="material-icons group-hover:rotate-12 transition-transform">download_for_offline</span>
                </button>
            </form>

            <div id="statusArea" class="hidden mt-10">
                <div class="flex justify-between text-[10px] font-bold text-sky-400 mb-2 uppercase tracking-tighter">
                    <span id="statusText">Connecting to Cloud...</span>
                    <span id="percent">0%</span>
                </div>
                <div class="w-full bg-slate-900 rounded-full overflow-hidden">
                    <div id="bar" class="progress-bar"></div>
                </div>
            </div>

            <div class="mt-12 flex items-center justify-between text-[10px] text-slate-600 font-bold uppercase tracking-widest border-t border-white/5 pt-6">
                <span class="flex items-center gap-1"><span class="w-1.5 h-1.5 bg-green-500 rounded-full"></span> GLOBAL NODE</span>
                <span>SECURED BY SAMI</span>
            </div>
        </div>
    </div>

    <script>
        const urlInput = document.getElementById('urlInput');
        const icon = document.getElementById('p-icon');
        const form = document.getElementById('masterForm');
        const statusArea = document.getElementById('statusArea');
        const bar = document.getElementById('bar');
        const statusText = document.getElementById('statusText');
        const percent = document.getElementById('percent');

        // Smart Detect
        urlInput.addEventListener('input', (e) => {
            const v = e.target.value.toLowerCase();
            if(v.includes('youtu')) { icon.innerText = 'play_circle'; icon.style.color = '#ef4444'; }
            else if(v.includes('inst')) { icon.innerText = 'camera_alt'; icon.style.color = '#d946ef'; }
            else if(v.includes('tik')) { icon.innerText = 'music_note'; icon.style.color = '#22d3ee'; }
            else { icon.innerText = 'link'; icon.style.color = '#64748b'; }
        });

        form.onsubmit = () => {
            document.getElementById('dlBtn').style.opacity = '0.5';
            document.getElementById('dlBtn').innerText = 'WORKING...';
            statusArea.classList.remove('hidden');
            
            let p = 0;
            const interval = setInterval(() => {
                p += Math.random() * 15;
                if(p >= 98) {
                    p = 99;
                    statusText.innerText = "Finalizing File...";
                    clearInterval(interval);
                }
                bar.style.width = p + '%';
                percent.innerText = Math.round(p) + '%';
                if(p > 30) statusText.innerText = "Extracting Media Streams...";
                if(p > 70) statusText.innerText = "Merging Audio/Video...";
            }, 800);
        };
    </script>
</body>
</html>
"""

# Background Cleanup Thread
def cleanup():
    while True:
        time.sleep(600)
        now = time.time()
        for f in os.listdir(DOWNLOAD_FOLDER):
            path = os.path.join(DOWNLOAD_FOLDER, f)
            if os.stat(path).st_mtime < now - 900:
                try: os.remove(path)
                except: pass

threading.Thread(target=cleanup, daemon=True).start()

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/download', methods=['POST'])
def download():
    url = request.form.get('url')
    mode = request.form.get('mode')
    quality = request.form.get('quality')
    
    ydl_opts = {
        'outtmpl': f'{DOWNLOAD_FOLDER}/%(title)s.%(ext)s',
        'format': f'bestvideo[height<={quality}]+bestaudio/best' if mode == 'mp4' else 'bestaudio/best',
        'quiet': True,
        'no_warnings': True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            file_path = ydl.prepare_filename(info)
            
        return send_file(file_path, as_attachment=True)
    except Exception as e:
        return f"<body style='background:#020617;color:red;padding:50px;'><h2>Critical Error</h2><p>{str(e)}</p><a href='/'>Retry</a></body>"

if __name__ == '__main__':
    # Dynamic Port for Render
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)