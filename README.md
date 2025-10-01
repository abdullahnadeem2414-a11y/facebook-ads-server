# Facebook Ad Video Analyzer

A Flask web application that extracts, downloads, and analyzes Facebook Ad Library videos.

## Features

✅ **Video Extraction**: Scrapes Facebook Ad Library using Playwright  
✅ **Metadata Collection**: Extracts duration, resolution, FPS, codecs, bitrate using FFprobe  
✅ **Audio Transcription**: Uses Faster-Whisper for speech-to-text  
✅ **Keyword Extraction**: NLTK-based analysis with POS tagging  
✅ **Fallback Systems**: URL parameter parsing when FFprobe fails  

## Requirements

- Python 3.13+
- FFmpeg (installed via winget)
- Virtual environment

## Installation

1. **Activate virtual environment:**
```powershell
myfirstproject\Scripts\activate
```

2. **Install dependencies:**
```powershell
pip install -r requirements.txt
```

3. **Install Playwright browsers:**
```powershell
playwright install chromium
```

4. **Verify FFmpeg is installed:**
```powershell
ffmpeg -version
```

## Usage

1. **Start the Flask app:**
```powershell
python app.py
```

2. **Open browser:**
Navigate to `http://127.0.0.1:5000`

3. **Enter Facebook Ad URL:**
Paste a Facebook Ad Library URL (e.g., `https://www.facebook.com/share/r/...`)

4. **View results:**
- Video URL
- Metadata (duration, resolution, codecs, bitrate, FPS)
- Transcript
- Top 10 keywords

## How It Works

### Pipeline
```
User Input (FB URL)
    ↓
Playwright Scraper → Extract video URL
    ↓
Download Video → Temp file
    ↓
FFprobe → Extract metadata (subprocess)
    ↓
Faster-Whisper → Transcribe audio
    ↓
NLTK → Extract keywords (POS tagging)
    ↓
Display Results
```

### Metadata Extraction
- **Primary**: FFprobe with subprocess calls
  - Duration, resolution, FPS, codecs, bitrate, file size
- **Fallback**: URL parameter parsing
  - Extracts from `duration_s`, `tag`, `bitrate` parameters
- **Final Fallback**: "Unknown" values with error message

### Keyword Extraction
- **Primary**: NLTK with POS tagging
  - Filters to nouns, adjectives, verbs only
  - Removes stopwords
- **Fallback**: Simple frequency counting

## Project Structure

```
facebook_adds/
├── app.py              # Flask application
├── analyzer.py         # Video analysis (metadata, transcription, keywords)
├── scraper.py          # Facebook video URL extraction
├── requirements.txt    # Python dependencies
└── myfirstproject/     # Virtual environment
```

## Troubleshooting

### Issue: "Error extracting metadata"
**Solution**: FFmpeg is correctly installed. If you see this error:
1. URLs expire quickly - scrape fresh URLs
2. Check FFprobe path in `analyzer.py` line 60
3. Fallback to URL parameters will activate automatically

### Issue: "No video found"
**Solution**: 
1. Ensure URL is from Facebook Ad Library
2. Login popup may block scraping - scraper automatically dismisses it
3. Check `debug_page.png` for screenshot

### Issue: "Transcription failed"
**Solution**:
1. Video may have no audio
2. Faster-Whisper model will download on first use
3. Check temp file exists and is valid video format

## Dependencies

- **Flask**: Web framework
- **Playwright**: Browser automation for scraping
- **faster-whisper**: Speech-to-text transcription  
- **NLTK**: Natural language processing for keywords
- **requests**: HTTP library for downloads
- **FFmpeg**: Video/audio processing (system binary)

## Notes

- Video URLs from Facebook expire after a short time
- Always scrape fresh URLs for each analysis
- Metadata fallback uses URL parameters when FFprobe fails
- Keywords are extracted from transcript using linguistic analysis
- Temp files are automatically cleaned up after analysis
