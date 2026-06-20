# Project Status Map & GPU Setup Guide

This document maps out the structure of the two projects under `CodeAlpha_AI_Internship`, instructions on how to run them, and details on setting up GPU-accelerated object detection once you have a fast internet connection.

---

## 📂 Project Structure Overview

The workspace contains two primary projects inside the virtual environment:
1. **FAQ Chatbot**: A text retrieval system using NLTK and TF-IDF similarity.
2. **Object Detection & Tracking**: A real-time surveillance dashboard leveraging YOLOv8.

---

## 🚀 How to Run the Projects

Both projects are built using **Streamlit** as their frontend web interfaces.

### 1. Run the FAQ Chatbot
1. Navigate to the project folder:
   ```bash
   cd FAQ_Chatbot
   ```
2. Activate the virtual environment (if not already active):
   ```bash
   ..\venv\Scripts\activate
   ```
3. Run the Streamlit application:
   ```bash
   streamlit run app.py
   ```

### 2. Run the Object Detection & Tracking System
1. Navigate to the project folder:
   ```bash
   cd Object_Detection_Tracking
   ```
2. Activate the virtual environment:
   ```bash
   ..\venv\Scripts\activate
   ```
3. Run the Streamlit application:
   ```bash
   streamlit run app.py
   ```

---

## ⚡ GPU Acceleration Configuration (YOLOv8)

The GPU setup requires installing PyTorch with CUDA support. Below is the exact status and final setup instructions:

### Current Setup Status
* **Detected Hardware**: NVIDIA GeForce RTX 3050 Laptop GPU (CUDA 12.8 compatible driver).
* **Current Software Environment**: The virtual environment (`venv`) currently uses CPU-only PyTorch, meaning YOLO runs on CPU.
* **Code Support**: The detector code is already fully configured to use GPU if PyTorch supports it:
  ```python
  # core/detector.py
  self.device = "cuda" if torch.cuda.is_available() else "cpu"
  ```

### Steps to Complete CUDA PyTorch Installation
Once you are on a faster internet connection, run the following commands to install PyTorch with CUDA:

1. Close any running IDEs, terminals, or Python processes that might be locking folders in `venv\Lib\site-packages`.
2. Run the following command to force-install the CUDA-enabled versions of PyTorch and torchvision without touching other dependencies (avoiding lock errors):
   ```bash
   .\venv\Scripts\pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121 --force-reinstall --no-deps
   ```
3. Verify that PyTorch successfully accesses the GPU:
   ```bash
   .\venv\Scripts\python -c "import torch; print('CUDA available:', torch.cuda.is_available()); print('Device Name:', torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'N/A')"
   ```
   *If successful, it will print `CUDA available: True` and your GPU name (`GeForce RTX 3050...`).*
