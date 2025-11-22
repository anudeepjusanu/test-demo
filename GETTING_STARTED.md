# Getting Started with Telugu Charanalu Playlist

This guide will help you get the Charanalu Playlist app up and running quickly.

## Quick Start

### Step 1: Install FFmpeg (Required for audio processing)

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install ffmpeg
```

**macOS:**
```bash
brew install ffmpeg
```

**Windows:**
1. Download FFmpeg from [ffmpeg.org](https://ffmpeg.org/download.html)
2. Extract and add to PATH

### Step 2: Set up the Backend

```bash
cd backend
chmod +x run.sh
./run.sh
```

This script will:
- Create a virtual environment
- Install all required Python packages
- Create necessary directories
- Start the Flask server on port 5000

### Step 3: Open the Frontend

In a new terminal:

```bash
# Navigate to project root
cd test-demo

# Start a simple HTTP server
python -m http.server 8000
```

Then open your browser and go to:
```
http://localhost:8000/charanalu-playlist.html
```

## Using the App

### 1. Add a Telugu Song

You can add songs in two ways:

**Option A: Search by Song Name**
- Enter a Telugu song name (e.g., "Butta Bomma", "Samajavaragamana")
- The app will search YouTube and download the first result

**Option B: Use YouTube URL**
- Copy a YouTube URL
- Paste it into the input field
- The app will download that specific video's audio

### 2. Extract Charanalu

1. (Optional) Enter a custom playlist name
2. Click "Download & Extract Charanalu"
3. Wait for the process to complete:
   - Downloading song...
   - Extracting charanalu (syllables)...
   - Creating playlist...

### 3. View Your Playlist

- Extracted syllables will appear as a grid
- Each syllable shows its text and timestamp
- Click on a syllable to play it (in full implementation)

### 4. Manage Playlists

- **Export**: Download playlist as JSON file
- **Delete**: Remove a single playlist
- **Clear All**: Remove all playlists

## Demo Mode

If you don't have all dependencies installed, the app will run in "demo mode":
- Uses mock data for song downloads
- Generates sample Telugu syllables
- Shows how the UI works without requiring external services

## Sample Songs to Try

Here are some popular Telugu songs you can search for:
- "Butta Bomma" from Ala Vaikunthapurramuloo
- "Samajavaragamana" from Ala Vaikunthapurramuloo
- "Inkem Inkem" from Geetha Govindam
- "Rangamma Mangamma" from Rangasthalam
- "Oo Antava" from Pushpa

## Troubleshooting

### Backend won't start
- Make sure Python 3.8+ is installed: `python --version`
- Check if port 5000 is already in use
- Try manually installing dependencies: `pip install -r requirements.txt`

### "FFmpeg not found" warning
- The app will work in demo mode without FFmpeg
- For full functionality, install FFmpeg (see Step 1)

### No syllables extracted
- Check your internet connection (needed for speech recognition)
- Try a different song (some audio quality may be poor)
- Check backend logs for errors

### CORS errors
- Make sure backend is running on port 5000
- Make sure frontend is served via HTTP server (not opened directly as file://)

## Advanced Configuration

### Environment Variables

Create `backend/.env` file:

```env
# Flask configuration
FLASK_ENV=development
FLASK_DEBUG=True

# Folders
UPLOAD_FOLDER=uploads
AUDIO_FOLDER=audio
OUTPUT_FOLDER=output

# Speech recognition
SPEECH_RECOGNITION_LANGUAGE=te-IN

# YouTube download
YOUTUBE_QUALITY=bestaudio
```

### Custom Port

To run backend on a different port:

```bash
cd backend
source venv/bin/activate
export FLASK_PORT=8080
python app.py
```

Then update the API URL in `script/charanalu-playlist.js`:
```javascript
this.apiUrl = 'http://localhost:8080/api';
```

## Next Steps

- Try different Telugu songs
- Export your playlists
- Check the code to understand how it works
- Contribute improvements!

## Need Help?

- Check the main [README.md](README.md) for detailed documentation
- Review the troubleshooting section above
- Check backend logs in the terminal
- Open an issue if you find bugs

## Tips

1. **Better Accuracy**: Use high-quality audio for better syllable extraction
2. **Storage**: Playlists are stored in browser localStorage (cleared if you clear browser data)
3. **Offline**: Speech recognition requires internet connection
4. **Performance**: Processing may take 30-60 seconds depending on song length

Enjoy creating your Telugu charanalu playlists!
