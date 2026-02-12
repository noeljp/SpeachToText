#!/usr/bin/env python3
"""
Test client for SpeechToText API.
"""
import sys
import json
import argparse
from pathlib import Path
import requests


def test_health(base_url: str):
    """Test the health endpoint."""
    print("🔍 Testing health endpoint...")
    try:
        response = requests.get(f"{base_url}/health")
        response.raise_for_status()
        data = response.json()
        print(f"✅ Health check passed: {json.dumps(data, indent=2)}")
        return True
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return False


def test_transcribe(
    base_url: str,
    token: str,
    audio_file: str,
    prompt: str = None,
    context: str = None,
    acronyms: list = None,
    language: str = None
):
    """Test the transcription endpoint."""
    print(f"🎤 Testing transcription with file: {audio_file}")
    
    if not Path(audio_file).exists():
        print(f"❌ Audio file not found: {audio_file}")
        return False
    
    try:
        headers = {"Authorization": f"Bearer {token}"}
        
        files = {"audio_file": open(audio_file, "rb")}
        
        data = {}
        if prompt:
            data["prompt"] = prompt
        if context:
            data["context"] = context
        if acronyms:
            data["acronyms"] = json.dumps(acronyms)
        if language:
            data["language"] = language
        
        print("📤 Sending request...")
        response = requests.post(
            f"{base_url}/transcribe",
            headers=headers,
            files=files,
            data=data
        )
        response.raise_for_status()
        
        result = response.json()
        
        print("\n✅ Transcription successful!")
        print(f"📝 Transcription: {result['transcription']}")
        print(f"🌍 Language: {result['language']}")
        print(f"⏱️  Duration: {result['duration']:.2f}s")
        print(f"⚡ Processing time: {result['processing_time']:.2f}s")
        print(f"🤖 Model: {result['model']}")
        if result.get('confidence'):
            print(f"📊 Confidence: {result['confidence']:.2%}")
        
        return True
        
    except requests.exceptions.HTTPError as e:
        print(f"❌ HTTP Error: {e}")
        if e.response is not None:
            print(f"Response: {e.response.text}")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def test_transcribe_stream(
    base_url: str,
    token: str,
    audio_file: str,
    prompt: str = None,
    context: str = None,
    acronyms: list = None,
    language: str = None
):
    """Test the streaming transcription endpoint."""
    print(f"🎤 Testing streaming transcription with file: {audio_file}")
    
    if not Path(audio_file).exists():
        print(f"❌ Audio file not found: {audio_file}")
        return False
    
    try:
        headers = {"Authorization": f"Bearer {token}"}
        
        files = {"audio_file": open(audio_file, "rb")}
        
        data = {}
        if prompt:
            data["prompt"] = prompt
        if context:
            data["context"] = context
        if acronyms:
            data["acronyms"] = json.dumps(acronyms)
        if language:
            data["language"] = language
        
        print("📤 Sending request...")
        response = requests.post(
            f"{base_url}/transcribe/stream",
            headers=headers,
            files=files,
            data=data,
            stream=True
        )
        response.raise_for_status()
        
        print("\n📊 Progress updates:")
        for line in response.iter_lines():
            if line:
                line = line.decode('utf-8')
                if line.startswith('data:'):
                    data_str = line[5:].strip()
                    try:
                        data = json.loads(data_str)
                        if 'progress' in data:
                            print(f"  {data['progress']}% - {data.get('message', '')}")
                        elif 'transcription' in data:
                            print(f"\n✅ Transcription complete!")
                            print(f"📝 Text: {data['transcription'][:100]}...")
                    except json.JSONDecodeError:
                        pass
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(description="Test SpeechToText API")
    parser.add_argument(
        "--url",
        default="http://localhost:3020",
        help="API base URL (default: http://localhost:3020)"
    )
    parser.add_argument(
        "--token",
        required=True,
        help="API authentication token"
    )
    parser.add_argument(
        "--file",
        help="Audio file path for transcription test"
    )
    parser.add_argument(
        "--prompt",
        help="Custom prompt for transcription"
    )
    parser.add_argument(
        "--context",
        help="Business context"
    )
    parser.add_argument(
        "--acronyms",
        help="Comma-separated list of acronyms"
    )
    parser.add_argument(
        "--language",
        help="Language code (e.g., 'fr', 'en')"
    )
    parser.add_argument(
        "--stream",
        action="store_true",
        help="Use streaming endpoint"
    )
    
    args = parser.parse_args()
    
    # Parse acronyms
    acronyms_list = None
    if args.acronyms:
        acronyms_list = [a.strip() for a in args.acronyms.split(',')]
    
    print(f"🌐 API URL: {args.url}\n")
    
    # Test health
    if not test_health(args.url):
        sys.exit(1)
    
    print()
    
    # Test transcription if file provided
    if args.file:
        if args.stream:
            success = test_transcribe_stream(
                args.url,
                args.token,
                args.file,
                args.prompt,
                args.context,
                acronyms_list,
                args.language
            )
        else:
            success = test_transcribe(
                args.url,
                args.token,
                args.file,
                args.prompt,
                args.context,
                acronyms_list,
                args.language
            )
        
        if not success:
            sys.exit(1)
    
    print("\n✅ All tests passed!")


if __name__ == "__main__":
    main()
