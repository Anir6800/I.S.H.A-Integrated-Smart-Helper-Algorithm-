# I.S.H.A V.4.0 - Enhanced AI Desktop Assistant

I.S.H.A (Intelligent System / Home Assistant) is a futuristic, voice-controlled desktop assistant built with Python. It features multiple theme support, comprehensive system controls, real-time monitoring, and integrates with Google's Gemini AI for advanced conversation and screen analysis capabilities.

## 🔒 Security First
This application prioritizes security by loading sensitive credentials (like API keys) from environment variables rather than hardcoding them in source code. Your API keys are never exposed in the codebase.

## 🖥️ Modern Interface
The application features a professional PyQt6-based GUI with smooth animations:
*   **Animated Holographic Core:** Smoothly rotating 3D rings with pulsing effects and orbiting particles
*   **Real-time System Monitor:** Live CPU, RAM, and battery usage with animated progress bars
*   **Tabbed Information Panels:** Organized weather, news, and chat history displays
*   **Modern Button Animations:** Hover effects and smooth transitions
*   **Multiple Themes:** Dark, Cyber, and Blue themes with instant switching
*   **Responsive Layout:** Resizable panels with professional splitters
*   **System Monitor:** Real-time CPU, RAM, and Battery usage bars.
*   **Weather Panel:** Live weather information with icons.
*   **News Ticker:** Auto-updating news headlines.
*   **Terminal Log:** A scrolling log of system actions and AI responses.
*   **Multiple Themes:** Dark, Cyber, and Blue themes available.

## ✨ Features

### 🤖 AI Integration
*   **Google Gemini Powered:** Uses `google-genai` (Model: `gemini-2.5-flash`) for general conversation.
*   **Screen Vision:** Can analyze current screen content on command (e.g., "Analyze screen").
*   **Memory System:** Remembers user preferences, personal details, and conversation history.

### 🛠 System Control
*   **App & Web Launching:** "Open Notepad", "Open Google", "Launch YouTube".
*   **Media Control:** Play/Pause, Next/Previous track, Stop music, Volume control.
*   **Power Management:** Lock Screen, Shutdown, Restart, Sleep (with safety verification).
*   **Screenshots:** Takes and saves screenshots with timestamps.
*   **File Management:** Search for files or create folders on the Desktop.
*   **System Monitoring:** Real-time CPU, RAM, and battery status.

### 🧠 Memory & Utilities
*   **Persistent Memory:** Remembers user name, personal details, and takes notes (`isha_memory.json`).
*   **Information:** Fetches real-time Weather, Google News headlines, and Wikipedia summaries.
*   **Dictation Mode:** Type what you speak.
*   **Reminders:** Set timed reminders.
*   **Calendar:** Built-in calendar viewer.

### 🎨 Enhanced UI
*   **Theme System:** Switch between Dark, Cyber, and Blue themes.
*   **Settings Panel:** Comprehensive settings for API keys, themes, voice settings, and email.
*   **Memory Viewer:** View and manage stored memory data.
*   **Chat Export:** Export conversation history to file.
*   **Log Management:** Clear logs and system monitoring.

## 📦 Installation

### Prerequisites
*   Python 3.x installed.
*   A microphone for voice commands.
*   A Google Gemini API Key (free from Google AI Studio).

### Dependencies
Install the required Python packages:
```
pip install tk pyttsx3 SpeechRecognition google-genai pyautogui pillow psutil pyjokes requests wikipedia AppOpener python-dotenv PyQt6 PyQt6-Charts
```

### API Key Setup (Secure)
1. Get your Google Gemini API key from [Google AI Studio](https://aistudio.google.com/app/apikey)
2. **Option 1 - Automatic Setup (Windows):**
   - Run `setup_env.bat` and follow the prompts
3. **Option 2 - Manual Setup:**
   - Create a `.env` file in the same directory as `main.py`
   - Copy the contents from `.env.example` and replace with your actual API key:
   ```
   GEMINI_API_KEY=your_actual_api_key_here
   ```
4. **Option 3 - System Environment Variable:**
   - Set `GEMINI_API_KEY` in your system environment variables

**Security Note:** Never commit your `.env` file to version control. The API key is now loaded from environment variables instead of being hardcoded in the source code.
```
pip install tk pyttsx3 SpeechRecognition google-genai pyautogui pillow psutil pyjokes requests wikipedia AppOpener
```

## 🎙️ Voice Commands

### Basic Commands
*   "Hello" / "Hi" - Greeting
*   "How are you" - Status check
*   "Time" - Current time
*   "Date" - Current date
*   "Weather" - Weather information
*   "News" - Latest headlines

### System Control
*   "Open [app/website]" - Launch applications or websites
*   "Volume up/down/mute" - Audio control
*   "Screenshot" - Take screenshot
*   "System status" - CPU/RAM/Battery info
*   "Lock screen" - Lock the computer
*   "Shutdown/Restart/Sleep" - Power management

### AI Features
*   "Analyze screen" - AI screen analysis
*   Any question - AI conversation

### Enhanced Features
*   "Show calendar" - Open calendar
*   "Check email" - Email checking
*   "Change theme to [Dark/Cyber/Blue]" - Theme switching
*   "View memory" - Memory viewer
*   "Export chat" - Save conversation
*   "Clear logs" - Clear terminal logs

### Memory & Personal
*   "My name is [name]" - Set name
*   "Remember that [note]" - Save notes
*   "What do you remember" - View notes
*   "Set default city [city]" - Weather location

## 🚀 Usage

1. Run the modern version: `python main_modern.py`
2. Configure your Gemini API key in environment variables
3. Use the text input field at the bottom or click the microphone button for voice commands
4. Monitor system stats in the left panel
5. View weather, news, and chat history in the right tabs
6. Switch themes from the Theme menu

### Interface Features
- **Left Panel:** System monitoring and quick action buttons
- **Center Panel:** Animated holographic core visualizer with status
- **Right Panel:** Tabbed information display (Weather/News/Chat)
- **Bottom Panel:** Text input and voice control buttons
- **Menu Bar:** Settings, themes, and tools

## � Security Features

### API Key Protection
- **Environment Variables:** API keys are loaded from environment variables, not hardcoded
- **No Code Exposure:** Sensitive credentials are never stored in source code
- **.env Support:** Optional `.env` file support for local development
- **Gitignored:** `.env` files are automatically excluded from version control

### Best Practices
- Never commit API keys to version control
- Use environment variables for sensitive data
- Regularly rotate API keys
- Monitor API usage for security
