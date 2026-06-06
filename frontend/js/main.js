// Main Application Initialization

document.addEventListener('DOMContentLoaded', async () => {
    // Check API connectivity
    try {
        const health = await api.health();
        console.log('Backend is healthy:', health);
    } catch (error) {
        console.error('Backend connection failed. Make sure the Flask server is running on port 5000');
        ui.addErrorMessage('Cannot connect to backend. Please start the server.');
    }

    // Auto-load user profile if exists
    try {
        const profile = await api.getProfile();
        if (profile.profile) {
            document.getElementById('profile-name').value = profile.profile.name || '';
            document.getElementById('profile-age').value = profile.profile.age || '';
            document.getElementById('elderly-mode').checked = profile.profile.elderly_mode || false;
        }
    } catch (error) {
        console.log('No existing profile found');
    }
});

// Service Worker registration (for offline support)
if ('serviceWorker' in navigator) {
    navigator.serviceWorker.register('/sw.js').catch(err => {
        console.log('Service Worker registration failed:', err);
    });
}

// Add global error handler
window.addEventListener('error', (event) => {
    console.error('Global error:', event.error);
    ui.addErrorMessage(`An error occurred: ${event.error.message}`);
});

// Prevent accidental page close
window.addEventListener('beforeunload', (event) => {
    if (ui.responseContainer.children.length > 1) {
        event.preventDefault();
        event.returnValue = '';
    }
});
