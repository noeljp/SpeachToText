# Example Usage Scenarios

## Basic Transcription

```python
import requests

url = "http://localhost:3020/transcribe"
headers = {"Authorization": "Bearer YOUR_TOKEN"}
files = {"audio_file": open("meeting.wav", "rb")}

response = requests.post(url, headers=headers, files=files)
result = response.json()

print(result["transcription"])
```

## Medical Transcription

```python
import requests

url = "http://localhost:3020/transcribe"
headers = {"Authorization": "Bearer YOUR_TOKEN"}

files = {
    "audio_file": open("medical_consultation.mp3", "rb")
}

data = {
    "prompt": "Medical consultation transcription",
    "context": "Cardiology department, patient consultation about heart conditions",
    "acronyms": '["ECG", "EKG", "MRI", "CT", "BP", "HR", "BPM", "ICU", "ER"]',
    "language": "fr"
}

response = requests.post(url, headers=headers, files=files, data=data)
result = response.json()

print(f"Patient consultation: {result['transcription']}")
print(f"Confidence: {result['confidence']:.1%}")
```

## Technical Meeting

```python
import requests

url = "http://localhost:3020/transcribe"
headers = {"Authorization": "Bearer YOUR_TOKEN"}

files = {"audio_file": open("tech_meeting.wav", "rb")}

data = {
    "prompt": "Technical architecture meeting",
    "context": "Discussion about microservices architecture, API design, and cloud deployment",
    "acronyms": '["API", "REST", "GraphQL", "AWS", "GCP", "K8s", "CI/CD", "DevOps"]',
    "language": "en"
}

response = requests.post(url, headers=headers, files=files, data=data)
print(response.json()["transcription"])
```

## Legal Transcription

```python
import requests

url = "http://localhost:3020/transcribe"
headers = {"Authorization": "Bearer YOUR_TOKEN"}

files = {"audio_file": open("hearing.wav", "rb")}

data = {
    "prompt": "Legal hearing transcription",
    "context": "Court hearing, formal legal proceedings",
    "acronyms": '["LLC", "Inc", "Corp", "vs", "et al", "TRO"]',
    "language": "en"
}

response = requests.post(url, headers=headers, files=files, data=data)
result = response.json()

# Save to file
with open("hearing_transcript.txt", "w") as f:
    f.write(result["transcription"])
```

## Streaming with Progress (JavaScript)

```javascript
const FormData = require('form-data');
const fs = require('fs');
const fetch = require('node-fetch');

async function transcribeWithProgress() {
    const form = new FormData();
    form.append('audio_file', fs.createReadStream('recording.mp3'));
    form.append('prompt', 'Podcast episode transcription');
    form.append('context', 'Technology podcast discussing AI and machine learning');
    form.append('acronyms', JSON.stringify(['AI', 'ML', 'DL', 'NLP', 'GPT']));

    const response = await fetch('http://localhost:3020/transcribe/stream', {
        method: 'POST',
        headers: {
            'Authorization': 'Bearer YOUR_TOKEN',
            ...form.getHeaders()
        },
        body: form
    });

    const reader = response.body;
    let buffer = '';

    reader.on('data', (chunk) => {
        buffer += chunk.toString();
        const lines = buffer.split('\n');
        buffer = lines.pop(); // Keep incomplete line in buffer

        for (const line of lines) {
            if (line.startsWith('data:')) {
                const data = JSON.parse(line.substring(5));
                
                if (data.progress !== undefined) {
                    console.log(`Progress: ${data.progress}% - ${data.message || ''}`);
                } else if (data.transcription) {
                    console.log('\nFinal transcription:');
                    console.log(data.transcription);
                }
            }
        }
    });
}

transcribeWithProgress();
```

## Batch Processing

```python
import os
import requests
from pathlib import Path
import json

def transcribe_directory(directory: str, token: str, output_dir: str = "transcripts"):
    """Transcribe all audio files in a directory."""
    
    url = "http://localhost:3020/transcribe"
    headers = {"Authorization": f"Bearer {token}"}
    
    os.makedirs(output_dir, exist_ok=True)
    
    audio_files = list(Path(directory).glob("*.wav")) + list(Path(directory).glob("*.mp3"))
    
    for audio_file in audio_files:
        print(f"Processing: {audio_file.name}")
        
        try:
            files = {"audio_file": open(audio_file, "rb")}
            response = requests.post(url, headers=headers, files=files)
            response.raise_for_status()
            
            result = response.json()
            
            # Save transcription
            output_file = Path(output_dir) / f"{audio_file.stem}.txt"
            with open(output_file, "w") as f:
                f.write(result["transcription"])
            
            # Save metadata
            metadata_file = Path(output_dir) / f"{audio_file.stem}_metadata.json"
            with open(metadata_file, "w") as f:
                json.dump({
                    "language": result["language"],
                    "duration": result["duration"],
                    "processing_time": result["processing_time"],
                    "confidence": result.get("confidence")
                }, f, indent=2)
            
            print(f"  ✅ Saved to {output_file}")
            
        except Exception as e:
            print(f"  ❌ Error: {e}")
    
    print(f"\n✅ Processed {len(audio_files)} files")

# Usage
transcribe_directory(
    directory="./recordings",
    token="YOUR_TOKEN",
    output_dir="./transcripts"
)
```

## Custom Integration with Progress Bar

```python
import requests
from tqdm import tqdm

def transcribe_with_progress_bar(audio_file: str, token: str):
    """Transcribe with a progress bar."""
    
    url = "http://localhost:3020/transcribe/stream"
    headers = {"Authorization": f"Bearer {token}"}
    files = {"audio_file": open(audio_file, "rb")}
    
    response = requests.post(url, headers=headers, files=files, stream=True)
    
    with tqdm(total=100, desc="Transcribing", unit="%") as pbar:
        last_progress = 0
        
        for line in response.iter_lines():
            if line:
                line = line.decode('utf-8')
                if line.startswith('data:'):
                    data_str = line[5:].strip()
                    try:
                        data = eval(data_str)  # Or use json.loads
                        
                        if 'progress' in data:
                            current_progress = data['progress']
                            pbar.update(current_progress - last_progress)
                            last_progress = current_progress
                        
                        elif 'transcription' in data:
                            pbar.update(100 - last_progress)
                            return data['transcription']
                    except:
                        pass
    
    return None

# Usage
transcription = transcribe_with_progress_bar("meeting.wav", "YOUR_TOKEN")
print(transcription)
```

## Error Handling Example

```python
import requests
from typing import Optional

def safe_transcribe(
    audio_file: str,
    token: str,
    max_retries: int = 3
) -> Optional[dict]:
    """Transcribe with error handling and retries."""
    
    url = "http://localhost:3020/transcribe"
    headers = {"Authorization": f"Bearer {token}"}
    
    for attempt in range(max_retries):
        try:
            files = {"audio_file": open(audio_file, "rb")}
            response = requests.post(url, headers=headers, files=files, timeout=300)
            
            if response.status_code == 200:
                return response.json()
            elif response.status_code == 401:
                print("❌ Authentication failed. Check your token.")
                return None
            elif response.status_code == 415:
                print("❌ Unsupported file format.")
                return None
            elif response.status_code == 413:
                print("❌ File too large.")
                return None
            else:
                print(f"⚠️  Attempt {attempt + 1}/{max_retries} failed: {response.status_code}")
                if attempt < max_retries - 1:
                    print("Retrying...")
                    continue
                else:
                    return None
                    
        except requests.exceptions.Timeout:
            print(f"⚠️  Attempt {attempt + 1}/{max_retries} timed out")
            if attempt < max_retries - 1:
                continue
        except Exception as e:
            print(f"❌ Error: {e}")
            return None
    
    return None

# Usage
result = safe_transcribe("recording.wav", "YOUR_TOKEN")
if result:
    print(f"Transcription: {result['transcription']}")
else:
    print("Transcription failed")
```

## Integration with Web Application (Flask)

```python
from flask import Flask, request, jsonify, render_template
import requests
import os

app = Flask(__name__)

API_URL = "http://localhost:3020"
API_TOKEN = os.getenv("API_TOKEN")

@app.route('/')
def index():
    return render_template('upload.html')

@app.route('/upload', methods=['POST'])
def upload():
    if 'file' not in request.files:
        return jsonify({"error": "No file provided"}), 400
    
    file = request.files['file']
    prompt = request.form.get('prompt', '')
    context = request.form.get('context', '')
    
    # Forward to transcription API
    files = {'audio_file': (file.filename, file.stream, file.content_type)}
    data = {
        'prompt': prompt,
        'context': context
    }
    headers = {'Authorization': f'Bearer {API_TOKEN}'}
    
    try:
        response = requests.post(
            f"{API_URL}/transcribe",
            headers=headers,
            files=files,
            data=data
        )
        response.raise_for_status()
        return jsonify(response.json())
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(port=5000)
```
