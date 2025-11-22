"""
YouTube Downloader Module
Handles downloading audio from YouTube videos or searching for songs
"""

import os
import logging
from datetime import datetime
import re

try:
    import yt_dlp as youtube_dl
except ImportError:
    try:
        import youtube_dl
    except ImportError:
        youtube_dl = None

logger = logging.getLogger(__name__)


class YouTubeDownloader:
    """
    Download audio from YouTube videos or search queries
    """

    def __init__(self, output_folder):
        self.output_folder = output_folder
        os.makedirs(output_folder, exist_ok=True)

        if youtube_dl is None:
            logger.warning("youtube_dl/yt-dlp not installed. Download functionality will be limited.")

    def download(self, input_data, is_url=False):
        """
        Download audio from YouTube

        Args:
            input_data (str): YouTube URL or search query
            is_url (bool): Whether input is a URL or search query

        Returns:
            dict: {
                'success': bool,
                'songName': str,
                'audioFile': str,
                'error': str (if failed)
            }
        """
        try:
            if youtube_dl is None:
                return self._download_mock(input_data)

            # Prepare download options
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_template = os.path.join(
                self.output_folder,
                f"{timestamp}_%(title)s.%(ext)s"
            )

            ydl_opts = {
                'format': 'bestaudio/best',
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
                'outtmpl': output_template,
                'quiet': True,
                'no_warnings': True,
            }

            # If not a URL, search for the song
            if not is_url:
                search_query = f"ytsearch1:{input_data} telugu song"
                logger.info(f"Searching for: {search_query}")
            else:
                search_query = input_data
                logger.info(f"Downloading from URL: {input_data}")

            # Download the audio
            with youtube_dl.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(search_query, download=True)

                # Get song info
                if 'entries' in info:
                    # It was a search
                    video = info['entries'][0]
                else:
                    video = info

                song_name = video.get('title', 'Unknown Song')
                video_id = video.get('id', timestamp)

                # Construct the output file path
                audio_file = os.path.join(
                    self.output_folder,
                    f"{timestamp}_{self._sanitize_filename(song_name)}.mp3"
                )

                # Find the actual downloaded file
                for file in os.listdir(self.output_folder):
                    if timestamp in file and file.endswith('.mp3'):
                        audio_file = os.path.join(self.output_folder, file)
                        break

                logger.info(f"Successfully downloaded: {song_name}")

                return {
                    'success': True,
                    'songName': song_name,
                    'audioFile': audio_file
                }

        except Exception as e:
            logger.error(f"Download failed: {str(e)}", exc_info=True)
            return {
                'success': False,
                'error': f"Download failed: {str(e)}"
            }

    def _download_mock(self, input_data):
        """
        Mock download for testing without youtube_dl

        Args:
            input_data (str): Song name or URL

        Returns:
            dict: Mock download response
        """
        logger.warning("Using mock download (youtube_dl not available)")

        # Extract song name from URL or use input directly
        if input_data.startswith('http'):
            # Try to extract title from URL
            match = re.search(r'[?&]v=([^&]+)', input_data)
            song_name = f"Song_{match.group(1)}" if match else "Unknown Song"
        else:
            song_name = input_data

        # Create a mock audio file path
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        audio_file = os.path.join(
            self.output_folder,
            f"{timestamp}_{self._sanitize_filename(song_name)}.mp3"
        )

        # Create an empty file for testing
        try:
            with open(audio_file, 'w') as f:
                f.write('')
            logger.info(f"Created mock audio file: {audio_file}")
        except Exception as e:
            logger.error(f"Failed to create mock file: {str(e)}")

        return {
            'success': True,
            'songName': song_name,
            'audioFile': audio_file
        }

    def _sanitize_filename(self, filename):
        """
        Sanitize filename to remove invalid characters

        Args:
            filename (str): Original filename

        Returns:
            str: Sanitized filename
        """
        # Remove invalid characters
        filename = re.sub(r'[<>:"/\\|?*]', '', filename)
        # Replace spaces with underscores
        filename = filename.replace(' ', '_')
        # Limit length
        if len(filename) > 100:
            filename = filename[:100]
        return filename

    def validate_url(self, url):
        """
        Validate if a string is a valid YouTube URL

        Args:
            url (str): URL to validate

        Returns:
            bool: True if valid YouTube URL
        """
        youtube_regex = (
            r'(https?://)?(www\.)?'
            '(youtube|youtu|youtube-nocookie)\.(com|be)/'
            '(watch\?v=|embed/|v/|.+\?v=)?([^&=%\?]{11})'
        )
        match = re.match(youtube_regex, url)
        return match is not None
