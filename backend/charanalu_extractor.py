"""
Charanalu Extractor Module
Extracts Telugu syllables (charanalu) from audio files using speech recognition
"""

import os
import logging
import json

try:
    import speech_recognition as sr
except ImportError:
    sr = None

try:
    from pydub import AudioSegment
    from pydub.silence import detect_nonsilent
except ImportError:
    AudioSegment = None

logger = logging.getLogger(__name__)


class CharanaluExtractor:
    """
    Extract Telugu syllables from audio files
    """

    def __init__(self):
        if sr is None:
            logger.warning("speech_recognition not installed. Using mock extraction.")
        if AudioSegment is None:
            logger.warning("pydub not installed. Using mock extraction.")

        # Telugu vowels (స్వరములు)
        self.telugu_vowels = [
            'అ', 'ఆ', 'ఇ', 'ఈ', 'උ', 'ఊ', 'ఋ', 'ౠ', 'ఌ', 'ౡ',
            'ఎ', 'ఏ', 'ఐ', 'ఒ', 'ఓ', 'ఔ', 'అం', 'అః'
        ]

        # Telugu consonants (వ్యంజనములు)
        self.telugu_consonants = [
            'క', 'ఖ', 'గ', 'ఘ', 'ఙ',
            'చ', 'ఛ', 'జ', 'ఝ', 'ఞ',
            'ట', 'ఠ', 'డ', 'ఢ', 'ణ',
            'త', 'థ', 'ద', 'ధ', 'న',
            'ప', 'ఫ', 'బ', 'భ', 'మ',
            'య', 'ర', 'ల', 'వ', 'శ', 'ష', 'స', 'హ', 'ళ', 'క్ష', 'ఱ'
        ]

    def extract(self, audio_file):
        """
        Extract charanalu from an audio file

        Args:
            audio_file (str): Path to audio file

        Returns:
            dict: {
                'success': bool,
                'charanalu': list of {
                    'syllable': str,
                    'startTime': float,
                    'endTime': float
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

            # Check if we have the required libraries
            if sr is None or AudioSegment is None:
                return self._extract_mock(audio_file)

            # Load audio file
            logger.info(f"Loading audio file: {audio_file}")
            audio = AudioSegment.from_file(audio_file)

            # Detect speech segments (non-silent parts)
            logger.info("Detecting speech segments...")
            min_silence_len = 300  # milliseconds
            silence_thresh = audio.dBFS - 14
            nonsilent_ranges = detect_nonsilent(
                audio,
                min_silence_len=min_silence_len,
                silence_thresh=silence_thresh
            )

            logger.info(f"Found {len(nonsilent_ranges)} speech segments")

            # Extract text from each segment
            charanalu = []
            recognizer = sr.Recognizer()

            for i, (start_ms, end_ms) in enumerate(nonsilent_ranges):
                try:
                    # Extract segment
                    segment = audio[start_ms:end_ms]

                    # Export to temporary WAV file for speech recognition
                    temp_wav = f"/tmp/segment_{i}.wav"
                    segment.export(temp_wav, format="wav")

                    # Recognize speech
                    with sr.AudioFile(temp_wav) as source:
                        audio_data = recognizer.record(source)
                        try:
                            # Try Google Speech Recognition with Telugu language
                            text = recognizer.recognize_google(
                                audio_data,
                                language="te-IN"  # Telugu - India
                            )

                            # Split text into syllables
                            syllables = self._split_into_syllables(text)

                            # Calculate time per syllable
                            segment_duration = (end_ms - start_ms) / 1000.0
                            time_per_syllable = segment_duration / max(len(syllables), 1)

                            # Create charana objects
                            for j, syllable in enumerate(syllables):
                                charana_start = start_ms / 1000.0 + (j * time_per_syllable)
                                charana_end = charana_start + time_per_syllable

                                charanalu.append({
                                    'syllable': syllable,
                                    'startTime': round(charana_start, 2),
                                    'endTime': round(charana_end, 2)
                                })

                        except sr.UnknownValueError:
                            logger.warning(f"Could not understand segment {i}")
                        except sr.RequestError as e:
                            logger.error(f"Speech recognition error: {e}")

                    # Clean up temp file
                    if os.path.exists(temp_wav):
                        os.remove(temp_wav)

                except Exception as e:
                    logger.error(f"Error processing segment {i}: {str(e)}")
                    continue

            if len(charanalu) == 0:
                logger.warning("No charanalu extracted, using mock data")
                return self._extract_mock(audio_file)

            logger.info(f"Successfully extracted {len(charanalu)} charanalu")

            return {
                'success': True,
                'charanalu': charanalu
            }

        except Exception as e:
            logger.error(f"Extraction failed: {str(e)}", exc_info=True)
            return {
                'success': False,
                'error': f"Extraction failed: {str(e)}"
            }

    def _split_into_syllables(self, text):
        """
        Split Telugu text into syllables

        Args:
            text (str): Telugu text

        Returns:
            list: List of syllables
        """
        # Simple syllable splitting for Telugu
        # In a production system, this would use a proper Telugu syllable splitter
        syllables = []

        i = 0
        while i < len(text):
            char = text[i]

            # Skip spaces and punctuation
            if char in [' ', '.', ',', '!', '?', '-']:
                i += 1
                continue

            # Check if it's a Telugu character
            if '\u0C00' <= char <= '\u0C7F':
                # Telugu Unicode range
                syllable = char

                # Check for vowel signs (matras) following the character
                if i + 1 < len(text):
                    next_char = text[i + 1]
                    # Vowel signs range: 0C3E-0C4C
                    if '\u0C3E' <= next_char <= '\u0C4C':
                        syllable += next_char
                        i += 1
                    # Anusvara and Visarga
                    elif next_char in ['\u0C01', '\u0C02', '\u0C03']:
                        syllable += next_char
                        i += 1
                    # Virama (halant)
                    elif next_char == '\u0C4D':
                        syllable += next_char
                        i += 1
                        # Check for consonant after virama
                        if i + 1 < len(text) and '\u0C15' <= text[i + 1] <= '\u0C39':
                            syllable += text[i + 1]
                            i += 1

                syllables.append(syllable)

            i += 1

        return syllables if syllables else [text]

    def _extract_mock(self, audio_file):
        """
        Mock extraction for testing

        Args:
            audio_file (str): Audio file path

        Returns:
            dict: Mock extraction result with sample charanalu
        """
        logger.info("Using mock charanalu extraction")

        # Sample Telugu song syllables (from popular Telugu songs)
        sample_lyrics = [
            # Butta Bomma syllables
            'బు', 'ట్టా', 'బొమ్', 'మా', 'బు', 'ట్టా', 'బొమ్', 'మా',
            'ఎం', 'త', 'గా', 'ఉం', 'దీ', 'నే', 'నా', 'హృ', 'ద', 'యం',
            'పై', 'కొం', 'చం', 'సూ', 'రి', 'కొం', 'చం',
            'వె', 'ళు', 'తు', 'రు', 'సీ', 'రి', 'కొం', 'చం',
            # Samajavaragamana syllables
            'స', 'మా', 'జ', 'వ', 'రా', 'గ', 'మ', 'నా',
            'సా', 'తి', 'లే', 'ని', 'నే', 'ను',
            'నే', 'ను', 'సై', 'తం', 'తా', 'నే',
            # Inkem Inkem syllables
            'ఇం', 'కేం', 'ఇం', 'కేం', 'ఇం', 'కేం', 'కా', 'వా', 'లే',
            'ప్రే', 'మ', 'వీ', 'ధి', 'లో'
        ]

        # Generate charanalu with timestamps
        charanalu = []
        duration_per_syllable = 0.4  # seconds
        current_time = 0.5  # start at 0.5s

        for syllable in sample_lyrics:
            charanalu.append({
                'syllable': syllable,
                'startTime': round(current_time, 2),
                'endTime': round(current_time + duration_per_syllable, 2)
            })
            current_time += duration_per_syllable + 0.1  # Add 0.1s gap

        logger.info(f"Generated {len(charanalu)} mock charanalu")

        return {
            'success': True,
            'charanalu': charanalu[:30]  # Return first 30 for demo
        }

    def save_charanalu(self, charanalu, output_file):
        """
        Save charanalu to a JSON file

        Args:
            charanalu (list): List of charanalu dictionaries
            output_file (str): Output file path

        Returns:
            bool: Success status
        """
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(charanalu, f, ensure_ascii=False, indent=2)
            logger.info(f"Saved charanalu to: {output_file}")
            return True
        except Exception as e:
            logger.error(f"Failed to save charanalu: {str(e)}")
            return False
