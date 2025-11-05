// WhatsApp Clone JavaScript Functionality

// Global variables
let userId = 'user_' + Math.random().toString(36).substr(2, 9);
let isProcessing = false;

// DOM elements
const messagesContainer = document.getElementById('messagesContainer');
const messageInput = document.getElementById('messageInput');
const typingIndicator = document.getElementById('typingIndicator');
const loadingOverlay = document.getElementById('loadingOverlay');
const imageInput = document.getElementById('imageInput');

// Initialize the application
function initializeApp() {
    // Focus on message input
    messageInput.focus();

    // Add welcome message
    addWelcomeMessage();

    // Set up event listeners
    setupEventListeners();
}

function setupEventListeners() {
    // Auto-resize textarea
    messageInput.addEventListener('input', adjustTextareaHeight);

    // Handle paste events for images
    messageInput.addEventListener('paste', handlePaste);

    // Handle drag and drop
    document.addEventListener('dragover', handleDragOver);
    document.addEventListener('drop', handleDrop);
}

// Add welcome message
function addWelcomeMessage() {
    const welcomeText = `🌱 Welcome to Cardamom AI Assistant!

I'm here to help you with:
• 📷 Disease detection from leaf photos
• 📊 Farm risk scenario analysis
• 💡 Expert farming advice

Upload a photo or ask me anything about cardamom farming! 🚀`;

    addMessage(welcomeText, false);
}

// Add message to chat
function addMessage(text, isUser, imageUrl = null) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${isUser ? 'user' : 'bot'}`;

    const messageBubble = document.createElement('div');
    messageBubble.className = 'message-bubble';

    // Add image if provided
    if (imageUrl) {
        const imageDiv = document.createElement('div');
        imageDiv.className = 'image-message';
        const img = document.createElement('img');
        img.src = imageUrl;
        img.alt = 'Uploaded image';
        imageDiv.appendChild(img);
        messageBubble.appendChild(imageDiv);
    }

    // Add text if provided
    if (text) {
        const textNode = document.createTextNode(text);
        messageBubble.appendChild(textNode);
    }

    // Add timestamp
    const timeDiv = document.createElement('div');
    timeDiv.className = 'message-time';
    timeDiv.textContent = getCurrentTime();
    messageBubble.appendChild(timeDiv);

    messageDiv.appendChild(messageBubble);
    messagesContainer.appendChild(messageDiv);

    // Scroll to bottom
    scrollToBottom();
}

// Get current time
function getCurrentTime() {
    const now = new Date();
    return now.toLocaleTimeString('en-US', { 
        hour: '2-digit', 
        minute: '2-digit', 
        hour12: false 
    });
}

// Scroll to bottom of messages
function scrollToBottom() {
    setTimeout(() => {
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }, 100);
}

// Show typing indicator
function showTypingIndicator() {
    typingIndicator.style.display = 'block';
    scrollToBottom();
}

// Hide typing indicator
function hideTypingIndicator() {
    typingIndicator.style.display = 'none';
}

// Show/hide loading overlay
function showLoading() {
    loadingOverlay.style.display = 'flex';
}

function hideLoading() {
    loadingOverlay.style.display = 'none';
}

// Adjust textarea height
function adjustTextareaHeight() {
    messageInput.style.height = 'auto';
    messageInput.style.height = Math.min(messageInput.scrollHeight, 120) + 'px';
}

// Handle keydown events
function handleKeyDown(event) {
    if (event.key === 'Enter' && !event.shiftKey) {
        event.preventDefault();
        sendMessage();
    }
}

// Send message
async function sendMessage() {
    const text = messageInput.value.trim();

    if (!text || isProcessing) return;

    // Clear input
    messageInput.value = '';
    adjustTextareaHeight();

    // Add user message
    addMessage(text, true);

    // Process message
    await processMessage(text);
}

// Process text message
async function processMessage(text) {
    isProcessing = true;
    showTypingIndicator();

    try {
        const response = await fetch('/api/send_message', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                message: text,
                user_id: userId
            })
        });

        const data = await response.json();

        if (response.ok) {
            hideTypingIndicator();
            addMessage(data.response, false);
        } else {
            hideTypingIndicator();
            addMessage(`❌ Error: ${data.error}`, false);
        }
    } catch (error) {
        hideTypingIndicator();
        addMessage(`❌ Network error: ${error.message}`, false);
    } finally {
        isProcessing = false;
    }
}

// Handle image upload
function handleImageUpload(event) {
    const file = event.target.files[0];
    if (file) {
        processImageUpload(file);
    }
    // Reset input
    event.target.value = '';
}

// Process image upload
async function processImageUpload(file) {
    if (isProcessing) return;

    // Validate file size (max 16MB)
    if (file.size > 16 * 1024 * 1024) {
        addMessage('❌ File size too large. Please select an image under 16MB.', false);
        return;
    }

    // Validate file type
    if (!file.type.startsWith('image/')) {
        addMessage('❌ Please select a valid image file.', false);
        return;
    }

    isProcessing = true;

    // Create preview URL
    const imageUrl = URL.createObjectURL(file);

    // Add user message with image
    addMessage('📷 Image uploaded', true, imageUrl);

    showTypingIndicator();

    try {
        const formData = new FormData();
        formData.append('image', file);
        formData.append('user_id', userId);

        const response = await fetch('/api/upload_image', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (response.ok) {
            hideTypingIndicator();
            addMessage(data.response, false);
        } else {
            hideTypingIndicator();
            addMessage(`❌ Error: ${data.error}`, false);
        }
    } catch (error) {
        hideTypingIndicator();
        addMessage(`❌ Network error: ${error.message}`, false);
    } finally {
        // Clean up preview URL
        URL.revokeObjectURL(imageUrl);
        isProcessing = false;
    }
}

// Send quick message (for menu buttons)
function sendQuickMessage(message) {
    if (isProcessing) return;

    messageInput.value = message;
    sendMessage();
}

// Clear chat
function clearChat() {
    // Clear all messages
    messagesContainer.innerHTML = '';

    // Add welcome message
    addWelcomeMessage();

    // Show confirmation
    setTimeout(() => {
        addMessage('🗑️ Chat cleared successfully!', false);
    }, 500);
}

// Handle paste events for images
function handlePaste(event) {
    const items = (event.clipboardData || event.originalEvent.clipboardData).items;

    for (let item of items) {
        if (item.type.indexOf('image') !== -1) {
            event.preventDefault();
            const blob = item.getAsFile();
            processImageUpload(blob);
            break;
        }
    }
}

// Handle drag over
function handleDragOver(event) {
    event.preventDefault();
    event.dataTransfer.dropEffect = 'copy';
}

// Handle drop
function handleDrop(event) {
    event.preventDefault();

    const files = event.dataTransfer.files;
    if (files.length > 0 && files[0].type.startsWith('image/')) {
        processImageUpload(files[0]);
    }
}

// Format message text (preserve line breaks and add basic formatting)
function formatMessageText(text) {
    return text
        .replace(/\n/g, '\n')
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/\*(.*?)\*/g, '<em>$1</em>');
}

// Auto-scroll to new messages with smooth animation
function smoothScrollToBottom() {
    const scrollHeight = messagesContainer.scrollHeight;
    const height = messagesContainer.clientHeight;
    const maxScrollTop = scrollHeight - height;

    messagesContainer.scrollTo({
        top: maxScrollTop,
        behavior: 'smooth'
    });
}

// Add message with enhanced formatting
function addFormattedMessage(text, isUser, imageUrl = null) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${isUser ? 'user' : 'bot'}`;

    const messageBubble = document.createElement('div');
    messageBubble.className = 'message-bubble';

    // Add image if provided
    if (imageUrl) {
        const imageDiv = document.createElement('div');
        imageDiv.className = 'image-message';
        const img = document.createElement('img');
        img.src = imageUrl;
        img.alt = 'Uploaded image';
        img.onload = () => smoothScrollToBottom();
        imageDiv.appendChild(img);
        messageBubble.appendChild(imageDiv);
    }

    // Add text if provided
    if (text) {
        const textDiv = document.createElement('div');
        textDiv.innerHTML = formatMessageText(text);
        messageBubble.appendChild(textDiv);
    }

    // Add timestamp
    const timeDiv = document.createElement('div');
    timeDiv.className = 'message-time';
    timeDiv.textContent = getCurrentTime();
    messageBubble.appendChild(timeDiv);

    messageDiv.appendChild(messageBubble);
    messagesContainer.appendChild(messageDiv);

    // Scroll to bottom
    smoothScrollToBottom();
}

// Enhanced error handling
function handleError(error, context = '') {
    console.error(`Error ${context}:`, error);

    const errorMessage = error.message || 'An unexpected error occurred';
    addMessage(`❌ ${context} Error: ${errorMessage}`, false);
}

// Connection status monitoring
function checkConnection() {
    return navigator.onLine;
}

// Retry mechanism for failed requests
async function retryRequest(requestFunction, maxRetries = 3, delay = 1000) {
    for (let i = 0; i < maxRetries; i++) {
        try {
            return await requestFunction();
        } catch (error) {
            if (i === maxRetries - 1) throw error;

            await new Promise(resolve => setTimeout(resolve, delay * Math.pow(2, i)));
        }
    }
}

// Initialize app when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();

    // Add connection monitoring
    window.addEventListener('online', () => {
        addMessage('🟢 Connection restored', false);
    });

    window.addEventListener('offline', () => {
        addMessage('🔴 Connection lost. Please check your internet.', false);
    });
});

// Keyboard shortcuts
document.addEventListener('keydown', function(event) {
    // Ctrl/Cmd + K to focus on input
    if ((event.ctrlKey || event.metaKey) && event.key === 'k') {
        event.preventDefault();
        messageInput.focus();
    }

    // Escape to clear input
    if (event.key === 'Escape') {
        messageInput.value = '';
        adjustTextareaHeight();
    }
});

// Prevent form submission on Enter in input
messageInput.addEventListener('keydown', function(event) {
    if (event.key === 'Enter' && !event.shiftKey) {
        event.preventDefault();
        sendMessage();
    }
});

// Auto-focus input when clicking anywhere in chat area
messagesContainer.addEventListener('click', function() {
    if (!window.getSelection().toString()) {
        messageInput.focus();
    }
});

// Smooth animations for UI elements
function addMessageWithAnimation(text, isUser, imageUrl = null) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${isUser ? 'user' : 'bot'}`;
    messageDiv.style.opacity = '0';
    messageDiv.style.transform = 'translateY(20px)';

    const messageBubble = document.createElement('div');
    messageBubble.className = 'message-bubble';

    if (imageUrl) {
        const imageDiv = document.createElement('div');
        imageDiv.className = 'image-message';
        const img = document.createElement('img');
        img.src = imageUrl;
        img.alt = 'Uploaded image';
        imageDiv.appendChild(img);
        messageBubble.appendChild(imageDiv);
    }

    if (text) {
        const textNode = document.createTextNode(text);
        messageBubble.appendChild(textNode);
    }

    const timeDiv = document.createElement('div');
    timeDiv.className = 'message-time';
    timeDiv.textContent = getCurrentTime();
    messageBubble.appendChild(timeDiv);

    messageDiv.appendChild(messageBubble);
    messagesContainer.appendChild(messageDiv);

    // Animate in
    setTimeout(() => {
        messageDiv.style.transition = 'all 0.3s ease-out';
        messageDiv.style.opacity = '1';
        messageDiv.style.transform = 'translateY(0)';
    }, 50);

    scrollToBottom();
}

// Replace the original addMessage with animated version
window.addMessage = addMessageWithAnimation;