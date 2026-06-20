# Workspace Installation and Setup Guide

This guide provides detailed setup instructions to run both the **FAQ Chatbot** and **Object Detection & Tracking** systems locally.

---

## Prerequisites

Before starting, ensure you have:
1. **Python 3.11+** installed (add it to your system PATH during installation).
2. **Git** installed (optional, to manage version control).
3. A functioning **webcam** (if you want to test real-time webcam tracking).

---

## Step 1: Clone or Open the Workspace

Open your terminal or command prompt and navigate to the directory where this workspace is located:

```bash
cd CodeAlpha_AI_Internship
```

---

## Step 2: Create a Virtual Environment

It is highly recommended to isolate your dependencies using a virtual environment:

```bash
# Create a virtual environment named 'venv'
python -m venv venv

# Activate the environment:
# Windows (Command Prompt)
venv\Scripts\activate

# Windows (PowerShell)
.\venv\Scripts\Activate.ps1

# Linux / macOS
source venv/bin/activate
```

---

## Step 3: Install Dependencies

You can install all requirements at once using the master requirements file:

```bash
pip install --upgrade pip
pip install -r requirements_master.txt
```

*Note: Depending on your hardware, installing `ultralytics` will download PyTorch. If you have an NVIDIA GPU, you may want to install PyTorch with CUDA support to accelerate object tracking.*

---

## Step 4: Run the FAQ Chatbot

1. Navigate to the chatbot directory:
   ```bash
   cd FAQ_Chatbot
   ```
2. Start the Streamlit application:
   ```bash
   streamlit run app.py
   ```
3. A browser window should open automatically at `http://localhost:8501`. If it doesn't, follow the URL printed in the terminal.

---

## Step 5: Run the Object Detection & Tracking System

1. Navigate to the tracking directory:
   ```bash
   cd ../Object_Detection_Tracking
   ```
2. Run the tracking script on a video file or webcam:
   ```bash
   # Run with webcam input (default)
   python main.py --source 0

   # Run with a video file
   python main.py --source path/to/your/video.mp4
   ```
3. Press `q` to exit the video display window.
4. Output recording and statistics will be saved in the `outputs/` folder.
