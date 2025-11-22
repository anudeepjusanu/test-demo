"""
Charanalu Playlist Backend API
Flask-based API for downloading Telugu songs and extracting syllables (charanalu)
"""

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os
import logging
from datetime import datetime

# Import processing modules
from audio_processor import AudioProcessor
from youtube_downloader import YouTubeDownloader
from charanalu_extractor import CharanaluExtractor

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for frontend communication

# Configuration
UPLOAD_FOLDER = 'uploads'
AUDIO_FOLDER = 'audio'
OUTPUT_FOLDER = 'output'

# Create necessary directories
for folder in [UPLOAD_FOLDER, AUDIO_FOLDER, OUTPUT_FOLDER]:
    os.makedirs(folder, exist_ok=True)

# Initialize processors
youtube_dl = YouTubeDownloader(AUDIO_FOLDER)
audio_processor = AudioProcessor()
charanalu_extractor = CharanaluExtractor()


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat()
    })


@app.route('/api/download', methods=['POST'])
def download_song():
    """
    Download a song from YouTube or search query

    Request body:
    {
        "input": "song name or youtube url",
        "isUrl": true/false
    }

    Response:
    {
        "success": true,
        "songName": "Song Title",
        "audioFile": "/path/to/audio.mp3"
    }
    """
    try:
        data = request.get_json()
        input_data = data.get('input')
        is_url = data.get('isUrl', False)

        if not input_data:
            return jsonify({
                'success': False,
                'error': 'No input provided'
            }), 400

        logger.info(f"Download request - Input: {input_data}, IsURL: {is_url}")

        # Download the song
        result = youtube_dl.download(input_data, is_url)

        if result['success']:
            logger.info(f"Download successful: {result['songName']}")
            return jsonify(result)
        else:
            logger.error(f"Download failed: {result.get('error')}")
            return jsonify(result), 500

    except Exception as e:
        logger.error(f"Error in download endpoint: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/extract-charanalu', methods=['POST'])
def extract_charanalu():
    """
    Extract charanalu (syllables) from an audio file

    Request body:
    {
        "audioFile": "/path/to/audio.mp3"
    }

    Response:
    {
        "success": true,
        "charanalu": [
            {
                "syllable": "బు",
                "startTime": 0.5,
                "endTime": 0.8
            },
            ...
        ]
    }
    """
    try:
        data = request.get_json()
        audio_file = data.get('audioFile')

        if not audio_file:
            return jsonify({
                'success': False,
                'error': 'No audio file provided'
            }), 400

        logger.info(f"Charanalu extraction request for: {audio_file}")

        # Check if file exists
        if not os.path.exists(audio_file):
            return jsonify({
                'success': False,
                'error': f'Audio file not found: {audio_file}'
            }), 404

        # Extract charanalu
        result = charanalu_extractor.extract(audio_file)

        if result['success']:
            logger.info(f"Extraction successful: {len(result['charanalu'])} charanalu found")
            return jsonify(result)
        else:
            logger.error(f"Extraction failed: {result.get('error')}")
            return jsonify(result), 500

    except Exception as e:
        logger.error(f"Error in extraction endpoint: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/segment-audio', methods=['POST'])
def segment_audio():
    """
    Segment an audio file based on charanalu timestamps

    Request body:
    {
        "audioFile": "/path/to/audio.mp3",
        "segments": [
            {
                "syllable": "బు",
                "startTime": 0.5,
                "endTime": 0.8
            }
        ]
    }

    Response:
    {
        "success": true,
        "segments": [
            {
                "syllable": "బు",
                "file": "/path/to/segment1.mp3"
            }
        ]
    }
    """
    try:
        data = request.get_json()
        audio_file = data.get('audioFile')
        segments = data.get('segments', [])

        if not audio_file or not segments:
            return jsonify({
                'success': False,
                'error': 'Audio file and segments are required'
            }), 400

        logger.info(f"Segmentation request for: {audio_file} with {len(segments)} segments")

        # Process segments
        result = audio_processor.segment_audio(audio_file, segments, OUTPUT_FOLDER)

        if result['success']:
            logger.info(f"Segmentation successful: {len(result['segments'])} segments created")
            return jsonify(result)
        else:
            logger.error(f"Segmentation failed: {result.get('error')}")
            return jsonify(result), 500

    except Exception as e:
        logger.error(f"Error in segmentation endpoint: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/audio/<path:filename>', methods=['GET'])
def serve_audio(filename):
    """Serve audio files"""
    try:
        file_path = os.path.join(AUDIO_FOLDER, filename)
        if os.path.exists(file_path):
            return send_file(file_path, mimetype='audio/mpeg')
        else:
            return jsonify({
                'success': False,
                'error': 'File not found'
            }), 404
    except Exception as e:
        logger.error(f"Error serving audio: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({
        'success': False,
        'error': 'Endpoint not found'
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    logger.error(f"Internal server error: {str(error)}", exc_info=True)
    return jsonify({
        'success': False,
        'error': 'Internal server error'
    }), 500


if __name__ == '__main__':
    logger.info("Starting Charanalu Playlist API Server...")
    app.run(host='0.0.0.0', port=5000, debug=True)
