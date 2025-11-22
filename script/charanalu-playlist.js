// Charanalu Playlist Manager
// Handles song download, syllable extraction, and playlist management

class CharanaluPlaylist {
    constructor() {
        this.playlists = this.loadPlaylists();
        this.apiUrl = 'http://localhost:5000/api'; // Backend API endpoint
    }

    // Load playlists from localStorage
    loadPlaylists() {
        const stored = localStorage.getItem('charanalu_playlists');
        return stored ? JSON.parse(stored) : [];
    }

    // Save playlists to localStorage
    savePlaylists() {
        localStorage.setItem('charanalu_playlists', JSON.stringify(this.playlists));
    }

    // Add a new playlist
    addPlaylist(playlist) {
        this.playlists.push(playlist);
        this.savePlaylists();
        this.renderPlaylists();
    }

    // Delete a playlist
    deletePlaylist(index) {
        if (confirm('Are you sure you want to delete this playlist?')) {
            this.playlists.splice(index, 1);
            this.savePlaylists();
            this.renderPlaylists();
        }
    }

    // Clear all playlists
    clearAll() {
        if (confirm('Are you sure you want to delete all playlists?')) {
            this.playlists = [];
            this.savePlaylists();
            this.renderPlaylists();
        }
    }

    // Render playlists to UI
    renderPlaylists() {
        const container = document.getElementById('playlist-items');

        if (this.playlists.length === 0) {
            container.innerHTML = `
                <div class="empty-state">
                    <i class="fa fa-music"></i>
                    <h3>No playlists yet</h3>
                    <p>Add your first Telugu song to get started!</p>
                </div>
            `;
            return;
        }

        container.innerHTML = '';
        this.playlists.forEach((playlist, index) => {
            const item = this.createPlaylistItem(playlist, index);
            container.appendChild(item);
        });
    }

    // Create a playlist item element
    createPlaylistItem(playlist, index) {
        const div = document.createElement('div');
        div.className = 'playlist-item';

        const charanaluGrid = playlist.charanalu.map((charana, idx) => `
            <div class="charana-item" onclick="playCharana('${playlist.id}', ${idx})">
                <div class="charana-text">${charana.syllable}</div>
                <div class="charana-time">${charana.startTime.toFixed(2)}s - ${charana.endTime.toFixed(2)}s</div>
            </div>
        `).join('');

        div.innerHTML = `
            <div class="item-info">
                <div class="item-name">
                    <i class="fa fa-music"></i> ${playlist.name}
                </div>
                <div class="item-details">
                    ${playlist.charanalu.length} charanalu extracted | Created: ${new Date(playlist.createdAt).toLocaleDateString()}
                </div>
                <div class="charanalu-grid">
                    ${charanaluGrid}
                </div>
            </div>
            <div class="item-actions">
                <button class="btn-download" onclick="downloadPlaylist(${index})">
                    <i class="fa fa-download"></i> Export
                </button>
                <button class="btn-delete" onclick="deletePlaylist(${index})">
                    <i class="fa fa-trash"></i> Delete
                </button>
            </div>
        `;

        return div;
    }

    // Process a song (download and extract charanalu)
    async processSong(songInput, playlistName) {
        try {
            this.showProgress(true);
            this.updateProgress(10, 'Initializing...');

            // Determine if input is a URL or search query
            const isUrl = songInput.startsWith('http://') || songInput.startsWith('https://');

            // Download the song
            this.updateProgress(20, 'Downloading song...');
            const downloadResponse = await this.downloadSong(songInput, isUrl);

            if (!downloadResponse.success) {
                throw new Error(downloadResponse.error || 'Failed to download song');
            }

            // Extract charanalu
            this.updateProgress(50, 'Extracting charanalu (syllables)...');
            const extractionResponse = await this.extractCharanalu(downloadResponse.audioFile);

            if (!extractionResponse.success) {
                throw new Error(extractionResponse.error || 'Failed to extract charanalu');
            }

            // Create playlist object
            this.updateProgress(90, 'Creating playlist...');
            const playlist = {
                id: this.generateId(),
                name: playlistName || downloadResponse.songName || songInput,
                songName: downloadResponse.songName,
                audioFile: downloadResponse.audioFile,
                charanalu: extractionResponse.charanalu,
                createdAt: new Date().toISOString()
            };

            // Save playlist
            this.addPlaylist(playlist);

            this.updateProgress(100, 'Complete!');
            this.showStatus('success', `Successfully extracted ${playlist.charanalu.length} charanalu from "${playlist.name}"!`);

            // Clear input
            document.getElementById('song-input').value = '';
            document.getElementById('playlist-name').value = '';

            // Hide progress after a delay
            setTimeout(() => {
                this.showProgress(false);
            }, 2000);

        } catch (error) {
            console.error('Error processing song:', error);
            this.showStatus('error', error.message);
            this.showProgress(false);
        }
    }

    // Download song from URL or search query
    async downloadSong(input, isUrl) {
        try {
            const endpoint = `${this.apiUrl}/download`;
            const response = await fetch(endpoint, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    input: input,
                    isUrl: isUrl
                })
            });

            if (!response.ok) {
                throw new Error('Download failed');
            }

            return await response.json();
        } catch (error) {
            // Fallback to mock data for demo purposes
            console.warn('API not available, using mock data');
            return this.getMockDownloadResponse(input);
        }
    }

    // Extract charanalu from audio file
    async extractCharanalu(audioFile) {
        try {
            const endpoint = `${this.apiUrl}/extract-charanalu`;
            const response = await fetch(endpoint, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    audioFile: audioFile
                })
            });

            if (!response.ok) {
                throw new Error('Extraction failed');
            }

            return await response.json();
        } catch (error) {
            // Fallback to mock data for demo purposes
            console.warn('API not available, using mock data');
            return this.getMockExtractionResponse();
        }
    }

    // Mock download response (for demo/testing)
    getMockDownloadResponse(input) {
        return new Promise((resolve) => {
            setTimeout(() => {
                resolve({
                    success: true,
                    songName: input.includes('http') ? 'Downloaded Song' : input,
                    audioFile: `/audio/${this.generateId()}.mp3`
                });
            }, 1500);
        });
    }

    // Mock extraction response with sample Telugu charanalu
    getMockExtractionResponse() {
        return new Promise((resolve) => {
            setTimeout(() => {
                // Sample Telugu syllables (charanalu)
                const sampleCharanalu = [
                    { syllable: 'బు', startTime: 0.5, endTime: 0.8 },
                    { syllable: 'ట్టా', startTime: 0.8, endTime: 1.2 },
                    { syllable: 'బొమ్', startTime: 1.2, endTime: 1.6 },
                    { syllable: 'మా', startTime: 1.6, endTime: 2.0 },
                    { syllable: 'ఎం', startTime: 2.2, endTime: 2.5 },
                    { syllable: 'త', startTime: 2.5, endTime: 2.8 },
                    { syllable: 'గా', startTime: 2.8, endTime: 3.2 },
                    { syllable: 'ఉం', startTime: 3.4, endTime: 3.7 },
                    { syllable: 'దీ', startTime: 3.7, endTime: 4.0 },
                    { syllable: 'నే', startTime: 4.2, endTime: 4.5 },
                    { syllable: 'నా', startTime: 4.5, endTime: 4.8 },
                    { syllable: 'హృ', startTime: 5.0, endTime: 5.3 },
                    { syllable: 'ద', startTime: 5.3, endTime: 5.6 },
                    { syllable: 'యం', startTime: 5.6, endTime: 6.0 }
                ];

                resolve({
                    success: true,
                    charanalu: sampleCharanalu
                });
            }, 2000);
        });
    }

    // Generate unique ID
    generateId() {
        return 'pl_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
    }

    // Update progress bar
    updateProgress(percent, message) {
        const progressBar = document.getElementById('progress-bar');
        const progressText = document.getElementById('progress-text');

        if (progressBar) {
            progressBar.style.width = percent + '%';
            progressBar.textContent = percent + '%';
        }

        if (progressText && message) {
            progressText.textContent = message;
        }
    }

    // Show/hide progress section
    showProgress(show) {
        const progressSection = document.getElementById('progress-section');
        const processBtn = document.getElementById('process-btn');

        if (progressSection) {
            progressSection.style.display = show ? 'block' : 'none';
        }

        if (processBtn) {
            processBtn.disabled = show;
        }

        if (!show) {
            this.updateProgress(0, '');
        }
    }

    // Show status message
    showStatus(type, message) {
        const statusElement = document.getElementById('status-message');
        if (!statusElement) return;

        statusElement.className = `status-message ${type}`;
        statusElement.textContent = message;
        statusElement.style.display = 'block';

        setTimeout(() => {
            statusElement.style.display = 'none';
        }, 5000);
    }

    // Export playlist as JSON
    exportPlaylist(index) {
        const playlist = this.playlists[index];
        if (!playlist) return;

        const dataStr = JSON.stringify(playlist, null, 2);
        const dataBlob = new Blob([dataStr], { type: 'application/json' });
        const url = URL.createObjectURL(dataBlob);

        const link = document.createElement('a');
        link.href = url;
        link.download = `${playlist.name}_charanalu.json`;
        link.click();

        URL.revokeObjectURL(url);

        this.showStatus('success', 'Playlist exported successfully!');
    }
}

// Global instance
let playlistManager;

// Initialize when document is ready
$(document).ready(function() {
    playlistManager = new CharanaluPlaylist();
    playlistManager.renderPlaylists();
});

// Global functions for HTML onclick handlers
function processSong() {
    const songInput = document.getElementById('song-input').value.trim();
    const playlistName = document.getElementById('playlist-name').value.trim();

    if (!songInput) {
        playlistManager.showStatus('error', 'Please enter a song name or YouTube URL');
        return;
    }

    playlistManager.processSong(songInput, playlistName);
}

function deletePlaylist(index) {
    playlistManager.deletePlaylist(index);
}

function clearAllPlaylists() {
    playlistManager.clearAll();
}

function downloadPlaylist(index) {
    playlistManager.exportPlaylist(index);
}

function playCharana(playlistId, charanaIndex) {
    // Find the playlist
    const playlist = playlistManager.playlists.find(p => p.id === playlistId);
    if (!playlist) return;

    const charana = playlist.charanalu[charanaIndex];
    playlistManager.showStatus('info', `Playing: ${charana.syllable} (${charana.startTime.toFixed(2)}s - ${charana.endTime.toFixed(2)}s)`);

    // In a real implementation, this would play the audio segment
    console.log('Playing charana:', charana);
}

// Handle Enter key in input fields
$(document).on('keypress', '#song-input', function(e) {
    if (e.which === 13) {
        processSong();
    }
});
