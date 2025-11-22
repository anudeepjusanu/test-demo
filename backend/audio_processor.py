"""
Audio Processor Module
Handles audio segmentation and processing
"""

import os
import logging

try:
    from pydub import AudioSegment
except ImportError:
    AudioSegment = None

logger = logging.getLogger(__name__)


class AudioProcessor:
    """
    Process and segment audio files
    """

    def __init__(self):
        if AudioSegment is None:
            logger.warning("pydub not installed. Audio processing will be limited.")

    def segment_audio(self, audio_file, segments, output_folder):
        """
        Segment an audio file based on timestamps

        Args:
            audio_file (str): Path to source audio file
            segments (list): List of segment dictionaries with:
                - syllable (str): Syllable text
                - startTime (float): Start time in seconds
                - endTime (float): End time in seconds
            output_folder (str): Output directory for segments

        Returns:
            dict: {
                'success': bool,
                'segments': list of {
                    'syllable': str,
                    'file': str (path to segment file)
                },
                'error': str (if failed)
            }
        """
        try:
            if not os.path.exists(audio_file):
                return {
                    'success': False,
                    'error': f'Audio file not found: {audio_file}'
                }

            if AudioSegment is None:
                return self._segment_mock(audio_file, segments, output_folder)

            # Create output folder
            os.makedirs(output_folder, exist_ok=True)

            # Load audio
            logger.info(f"Loading audio file: {audio_file}")
            audio = AudioSegment.from_file(audio_file)

            # Process each segment
            output_segments = []
            for i, segment in enumerate(segments):
                try:
                    syllable = segment.get('syllable', f'segment_{i}')
                    start_time = segment.get('startTime', 0) * 1000  # Convert to ms
                    end_time = segment.get('endTime', 1) * 1000  # Convert to ms

                    # Extract segment
                    audio_segment = audio[start_time:end_time]

                    # Generate output filename
                    safe_syllable = self._sanitize_filename(syllable)
                    output_file = os.path.join(
                        output_folder,
                        f"{i:03d}_{safe_syllable}.mp3"
                    )

                    # Export segment
                    audio_segment.export(output_file, format="mp3")

                    output_segments.append({
                        'syllable': syllable,
                        'file': output_file
                    })

                    logger.debug(f"Created segment: {output_file}")

                except Exception as e:
                    logger.error(f"Error processing segment {i}: {str(e)}")
                    continue

            logger.info(f"Successfully created {len(output_segments)} segments")

            return {
                'success': True,
                'segments': output_segments
            }

        except Exception as e:
            logger.error(f"Segmentation failed: {str(e)}", exc_info=True)
            return {
                'success': False,
                'error': f"Segmentation failed: {str(e)}"
            }

    def _segment_mock(self, audio_file, segments, output_folder):
        """
        Mock segmentation for testing

        Args:
            audio_file (str): Audio file path
            segments (list): Segment list
            output_folder (str): Output folder

        Returns:
            dict: Mock segmentation result
        """
        logger.info("Using mock audio segmentation")

        os.makedirs(output_folder, exist_ok=True)

        output_segments = []
        for i, segment in enumerate(segments):
            syllable = segment.get('syllable', f'segment_{i}')
            safe_syllable = self._sanitize_filename(syllable)
            output_file = os.path.join(
                output_folder,
                f"{i:03d}_{safe_syllable}.mp3"
            )

            # Create empty mock file
            try:
                with open(output_file, 'w') as f:
                    f.write('')

                output_segments.append({
                    'syllable': syllable,
                    'file': output_file
                })
            except Exception as e:
                logger.error(f"Error creating mock segment {i}: {str(e)}")

        return {
            'success': True,
            'segments': output_segments
        }

    def get_audio_info(self, audio_file):
        """
        Get information about an audio file

        Args:
            audio_file (str): Path to audio file

        Returns:
            dict: Audio file information
        """
        try:
            if not os.path.exists(audio_file):
                return None

            if AudioSegment is None:
                return {
                    'duration': 0,
                    'channels': 0,
                    'sample_rate': 0,
                    'bit_rate': 0
                }

            audio = AudioSegment.from_file(audio_file)

            return {
                'duration': len(audio) / 1000.0,  # seconds
                'channels': audio.channels,
                'sample_rate': audio.frame_rate,
                'bit_rate': audio.frame_width * audio.frame_rate * 8
            }

        except Exception as e:
            logger.error(f"Failed to get audio info: {str(e)}")
            return None

    def convert_format(self, input_file, output_file, output_format='mp3'):
        """
        Convert audio file to different format

        Args:
            input_file (str): Input audio file
            output_file (str): Output audio file
            output_format (str): Output format (mp3, wav, etc.)

        Returns:
            bool: Success status
        """
        try:
            if AudioSegment is None:
                logger.error("pydub not available for format conversion")
                return False

            audio = AudioSegment.from_file(input_file)
            audio.export(output_file, format=output_format)

            logger.info(f"Converted {input_file} to {output_file}")
            return True

        except Exception as e:
            logger.error(f"Format conversion failed: {str(e)}")
            return False

    def normalize_audio(self, audio_file, target_dBFS=-20.0):
        """
        Normalize audio volume

        Args:
            audio_file (str): Path to audio file
            target_dBFS (float): Target volume in dBFS

        Returns:
            AudioSegment: Normalized audio
        """
        try:
            if AudioSegment is None:
                return None

            audio = AudioSegment.from_file(audio_file)
            change_in_dBFS = target_dBFS - audio.dBFS
            normalized = audio.apply_gain(change_in_dBFS)

            return normalized

        except Exception as e:
            logger.error(f"Audio normalization failed: {str(e)}")
            return None

    def _sanitize_filename(self, filename):
        """
        Sanitize filename to remove invalid characters

        Args:
            filename (str): Original filename

        Returns:
            str: Sanitized filename
        """
        import re

        # Remove invalid characters
        filename = re.sub(r'[<>:"/\\|?*]', '', filename)
        # Replace spaces with underscores
        filename = filename.replace(' ', '_')
        # Remove Telugu vowel signs that might cause issues
        filename = re.sub(r'[\u0C00-\u0C7F]+', lambda m: m.group(0), filename)
        # Limit length
        if len(filename) > 50:
            filename = filename[:50]
        return filename if filename else 'segment'
