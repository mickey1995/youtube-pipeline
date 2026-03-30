# I Was There — Autonomous YouTube Pipeline

## Setup

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

Also make sure FFmpeg is installed:
```bash
# Mac
brew install ffmpeg

# Ubuntu/Debian
sudo apt install ffmpeg
```

### 2. Set your OpenAI API key
```bash
export OPENAI_API_KEY="sk-..."
```

### 3. Set up YouTube API
1. Go to https://console.cloud.google.com
2. Create a project → Enable "YouTube Data API v3"
3. Create OAuth 2.0 credentials (Desktop app)
4. Download `client_secrets.json` and put it in this folder
5. First run will open a browser for OAuth consent — after that it's automatic

### 4. Test run (uploads as private)
Change `privacyStatus` to `"private"` in `youtube_uploader.py`, then:
```bash
python run_pipeline.py
```

### 5. Schedule daily runs
```bash
# Open crontab
crontab -e

# Add this line (runs at 6am daily)
0 6 * * * cd /path/to/pipeline && python run_pipeline.py >> logs/pipeline.log 2>&1
```

## Cost estimate per video
| Step | Tool | Est. Cost |
|------|------|-----------|
| Script (1000 words) | GPT-4o | ~$0.02 |
| Image prompts | GPT-4o | ~$0.01 |
| Images (10 × DALL-E 3) | DALL-E 3 | ~$0.40 |
| Voiceover (1000 words) | OpenAI TTS | ~$0.015 |
| Metadata | GPT-4o | ~$0.01 |
| **Total** | | **~$0.45/video** |

~$13.50/month for daily posting.

## Add more events
Edit the `EVENTS` list in `script_generator.py`. The more entries, the less repetition.
