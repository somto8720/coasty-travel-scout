# ✈️ Coasty Travel Deal Scout

An autonomous AI agent built for the [Coasty](https://coasty.ai/) Hackathon that navigates Google Flights, wrestles with complex UI components (like dynamic date pickers and autocomplete dropdowns), and extracts the cheapest weekend flight deal from NYC to London.

This project demonstrates the raw spatial reasoning and UI interaction capabilities of Coasty's Cloud API.

## 🚀 Features
- **Zero Playwright / Puppeteer Setup**: Uses Coasty's /v1/tasks API to drive a cloud browser using natural language.
- **Complex UI Navigation**: Successfully handles Google Flights autocomplete dropdowns and dynamic calendar pickers.
- **Auto-Retry Resilience**: Built-in logic to automatically retry agent deployment if Coasty's compute capacity is temporarily exhausted.
- **Flight Recorder**: Generates a frame-by-frame HTML telemetry report (	ravel_recorder.html) to visualize the agent's reasoning.
- **Auto GIF Generation**: Stitches the Coasty screenshots into a 	ravel_replay.gif for easy sharing on social media.

## 🛠️ Setup Instructions

### Prerequisites
Make sure you have [uv](https://github.com/astral-sh/uv) installed to handle Python dependencies instantly.

### 1. Set your API Key
Set your Coasty API key in your environment or directly inside the .bat file:
`ash
set COASTY_API_KEY=sk-coasty-...
`

### 2. Run the Agent
We provide a simple batch script that installs dependencies (equests, pillow) and launches the cloud agent:
`ash
RUN_TRAVEL_AGENT.bat
`

### 3. View the Results
When the agent finishes, it will automatically download the telemetry and generate:
1. 	ravel_recorder.html: Open this in your browser to see a frame-by-frame breakdown of every click, move, and thought the AI had.
2. 	ravel_replay.gif: An animated replay of the agent navigating Google Flights.

## 📁 Repository Structure
* 	ravel_agent.py: The main script that interfaces with the Coasty Cloud API, handles capacity retries, and generates the telemetry GIF/HTML.
* RUN_TRAVEL_AGENT.bat: Quick-start launcher.
* local_travel.py: A local fallback version of the agent that uses pyautogui and mss to run the exact same workflow locally on your physical screen (useful when cloud servers are full).
* scratch_fetch.py: A utility script to manually fetch screenshots and generate reports from past run IDs.
