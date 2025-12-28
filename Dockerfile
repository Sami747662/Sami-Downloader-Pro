# 1. Python ki light-weight image use karein
FROM python:3.10-slim

# 2. Server par FFmpeg install karne ki command (Boht zaroori hai)
RUN apt-get update && apt-get install -y ffmpeg && rm -rf /var/lib/apt/lists/*

# 3. Work directory set karein
WORKDIR /app

# 4. Apni requirements file copy aur install karein
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 5. Baqi sara code copy karein
COPY . .

# 6. Gunicorn server ke zariye app ko run karein
# Note: Render hamesha port 10000 ya custom port mangta hai, hum 8080 use karenge
CMD ["gunicorn", "--bind", "0.0.0.0:8080", "app:app"]