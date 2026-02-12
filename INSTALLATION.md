# Installation Guide

## Quick Start

### Option 1: Docker (Recommended)

1. **Configure the API**:
   ```bash
   cp .env.example .env
   # Edit .env and set your API_TOKEN
   nano .env
   ```

2. **Build and run**:
   ```bash
   chmod +x start.sh
   ./start.sh docker
   ```

   Or manually:
   ```bash
   docker-compose up --build
   ```

3. **Verify it's running**:
   ```bash
   curl http://localhost:3020/health
   ```

### Option 2: Local Development

1. **Prerequisites**:
   - Python 3.11+
   - FFmpeg
   - libsndfile

2. **Install dependencies**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Configure**:
   ```bash
   cp .env.example .env
   cp config/config.yaml.example config/config.yaml
   # Edit these files with your settings
   ```

4. **Run the API**:
   ```bash
   ./start.sh local
   ```

   Or manually:
   ```bash
   python3 -m uvicorn app.main:app --host 0.0.0.0 --port 3020
   ```

## Configuration

### Environment Variables (.env)

```bash
API_TOKEN=your-secret-token-here-change-this
PORT=3020
MODEL_SIZE=medium  # Options: tiny, base, small, medium, large
DEVICE=cpu         # Options: cpu, cuda
COMPUTE_TYPE=int8  # Options: int8, int8_float16, float16, float32
LOG_LEVEL=INFO
```

### Model Selection

- **tiny**: Fastest, lowest accuracy (~1GB RAM)
- **base**: Fast, decent accuracy (~1GB RAM)
- **small**: Good balance (~2GB RAM)
- **medium**: High accuracy (~5GB RAM) - **Recommended**
- **large**: Best accuracy (~10GB RAM)

### GPU Support

To use GPU acceleration:

1. Install CUDA toolkit
2. Set `DEVICE=cuda` in `.env`
3. Set `COMPUTE_TYPE=float16` for better performance

For Docker with GPU:
```bash
# Uncomment GPU section in docker-compose.yml
docker-compose up
```

## Testing the API

### Using the test client:

```bash
python3 test_api.py \
  --token YOUR_TOKEN \
  --file sample.wav \
  --prompt "Medical transcription" \
  --context "Discussion about cardiology" \
  --acronyms "ECG,MRI,CT,ICU"
```

### Using curl:

```bash
curl -X POST http://localhost:3020/transcribe \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "audio_file=@sample.wav" \
  -F "prompt=Technical meeting" \
  -F "context=Software development discussion"
```

## Production Deployment

### Security Checklist

- ✅ Change default API_TOKEN
- ✅ Use HTTPS (reverse proxy like Nginx)
- ✅ Set appropriate file size limits
- ✅ Configure log rotation
- ✅ Enable firewall rules
- ✅ Use non-root user (done in Docker)

### Reverse Proxy (Nginx)

```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    client_max_body_size 100M;
    
    location / {
        proxy_pass http://localhost:3020;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        
        # For streaming endpoint
        proxy_buffering off;
        proxy_cache off;
    }
}
```

### Monitoring

Check logs:
```bash
# Docker
docker-compose logs -f

# Local
tail -f logs/api.log
```

Monitor health:
```bash
watch -n 5 'curl -s http://localhost:3020/health | jq'
```

## Troubleshooting

### Model Download Issues

First run downloads the Whisper model (~1.5GB for medium). This may take time.

### Memory Issues

- Use smaller model (small instead of medium)
- Reduce compute_type to int8
- Limit concurrent requests

### Permission Issues

```bash
sudo chown -R $USER:$USER /tmp/audio
chmod 755 /tmp/audio
```

### Port Already in Use

```bash
# Change PORT in .env
PORT=3021

# Or kill existing process
lsof -ti:3020 | xargs kill -9
```

## Upgrading

```bash
git pull
docker-compose down
docker-compose up --build
```

## Support

For issues, check:
1. Logs: `docker-compose logs` or `logs/api.log`
2. Health endpoint: `curl http://localhost:3020/health`
3. Disk space for model and temp files
4. Memory usage (especially with large model)
