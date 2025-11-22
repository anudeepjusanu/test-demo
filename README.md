# Telugu Charanalu Playlist Creator

A web application for creating playlists of Telugu song syllables (charanalu). This app allows you to:
- Download Telugu songs from YouTube
- Automatically extract syllables (charanalu) from the songs
- Create and manage playlists of extracted syllables
- Play and export individual syllables

## Features

- **YouTube Integration**: Download songs directly from YouTube URLs or search by song name
- **Automatic Syllable Extraction**: Uses speech recognition to extract Telugu syllables
- **Playlist Management**: Create, view, and manage multiple playlists
- **Export Functionality**: Export playlists as JSON files
- **Responsive Design**: Works on desktop and mobile devices

## Project Structure

```
test-demo/
├── backend/                    # Python backend
│   ├── app.py                 # Flask API server
│   ├── youtube_downloader.py  # YouTube download module
│   ├── charanalu_extractor.py # Syllable extraction module
│   ├── audio_processor.py     # Audio processing module
│   └── requirements.txt       # Python dependencies
├── script/                     # JavaScript files
│   ├── index.js              # Main JS file
│   └── charanalu-playlist.js # Playlist functionality
├── charanalu-playlist.html    # Main playlist page
├── index.html                 # Home page
└── README.md                  # This file
```

## Prerequisites

- Python 3.8 or higher
- Node.js (optional, for development)
- FFmpeg (for audio processing)

### Installing FFmpeg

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
Download from [ffmpeg.org](https://ffmpeg.org/download.html)

## Installation

### 1. Clone the repository

```bash
git clone <repository-url>
cd test-demo
```

### 2. Set up Python backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Run the backend server

```bash
python app.py
```

The backend will start on `http://localhost:5000`

### 4. Open the frontend

Open `charanalu-playlist.html` in your web browser, or serve it using a simple HTTP server:

```bash
# Using Python
python -m http.server 8000

# Then open http://localhost:8000/charanalu-playlist.html
```

## Usage

### Adding a Song

1. Open the Charanalu Playlist page
2. Enter a Telugu song name (e.g., "Butta Bomma") or YouTube URL
3. Optionally, enter a custom playlist name
4. Click "Download & Extract Charanalu"
5. Wait for the process to complete

### Managing Playlists

- **View Charanalu**: Click on any syllable to play it (in the full implementation)
- **Export Playlist**: Click the "Export" button to download as JSON
- **Delete Playlist**: Click the "Delete" button to remove a playlist
- **Clear All**: Click "Clear All" to remove all playlists

### API Endpoints

The backend provides the following REST API endpoints:

- `GET /api/health` - Health check
- `POST /api/download` - Download a song
- `POST /api/extract-charanalu` - Extract syllables from audio
- `POST /api/segment-audio` - Segment audio into syllables
- `GET /api/audio/<filename>` - Serve audio files

## Configuration

Create a `.env` file in the `backend/` directory for configuration:

```env
FLASK_ENV=development
FLASK_DEBUG=True
UPLOAD_FOLDER=uploads
AUDIO_FOLDER=audio
OUTPUT_FOLDER=output
```

## Development

### Backend Development

The backend uses Flask and provides a RESTful API. Key modules:

- **app.py**: Main Flask application with API routes
- **youtube_downloader.py**: Handles YouTube downloads using yt-dlp
- **charanalu_extractor.py**: Extracts Telugu syllables using speech recognition
- **audio_processor.py**: Audio segmentation and processing

### Frontend Development

The frontend uses vanilla JavaScript with jQuery and Bootstrap. Key files:

- **charanalu-playlist.html**: Main UI
- **charanalu-playlist.js**: Playlist management logic

## How It Works

1. **Download**: The app downloads audio from YouTube using yt-dlp
2. **Speech Detection**: Detects non-silent segments in the audio using pydub
3. **Speech Recognition**: Uses Google Speech Recognition API with Telugu language support
4. **Syllable Splitting**: Splits recognized text into Telugu syllables
5. **Storage**: Saves playlists in browser localStorage
6. **Playback**: Allows playing individual syllables (requires full implementation)

## Known Limitations

- Speech recognition requires an internet connection
- Accuracy depends on audio quality and pronunciation
- Some syllables may be incorrectly split
- Demo mode uses mock data when dependencies are missing

## Future Enhancements

- [ ] Audio playback for individual syllables
- [ ] Better Telugu syllable splitting algorithm
- [ ] Offline speech recognition
- [ ] Waveform visualization
- [ ] User authentication
- [ ] Cloud storage for playlists
- [ ] Mobile app version

## Troubleshooting

### "youtube_dl not installed" error
```bash
pip install yt-dlp
```

### "pydub not installed" error
```bash
pip install pydub
# Also ensure FFmpeg is installed
```

### "speech_recognition not installed" error
```bash
pip install SpeechRecognition
```

### CORS errors
Make sure the backend server is running and flask-cors is installed:
```bash
pip install flask-cors
```

## Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

This project is open source and available under the MIT License.

## Acknowledgments

- Uses yt-dlp for YouTube downloads
- Uses Google Speech Recognition for Telugu text extraction
- Built with Flask, Bootstrap, and jQuery
- Telugu language processing
