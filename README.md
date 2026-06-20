# CodeAlpha AI Internship Projects

Welcome to the CodeAlpha AI Internship project workspace. This repository contains two independent, industry-standard artificial intelligence projects developed as part of the internship curriculum:

1. **FAQ Chatbot**: An NLP-driven, interactive FAQ retrieval system built with Streamlit, NLTK, and Scikit-Learn.
2. **Object Detection & Tracking**: A real-time computer vision system that detects and tracks objects using YOLOv8, OpenCV, and custom centroid tracking.

---

## Folder Structure

```text
CodeAlpha_AI_Internship/
│
├── FAQ_Chatbot/                       # NLP FAQ Chatbot Project
│   ├── app.py                         # Streamlit Dashboard App
│   ├── chatbot.py                     # FAQ Matching & TF-IDF Logic
│   ├── preprocessing.py               # Text Preprocessing & Cleaning
│   ├── faq_data/
│   │   └── faq.json                   # FAQ Dataset (JSON format)
│   ├── models/                        # Saved vectorizers & serialized models
│   ├── assets/                        # UI images & visual elements
│   ├── tests/                         # Unit tests
│   ├── requirements.txt               # Chatbot-specific dependencies
│   ├── README.md                      # Chatbot-specific documentation
│   └── .gitignore
│
├── Object_Detection_Tracking/         # CV Object Tracking Project
│   ├── main.py                        # Program entrypoint & stream controller
│   ├── detector.py                    # YOLOv8 object detector module
│   ├── tracker.py                     # Custom multi-object tracker module
│   ├── utils.py                       # Drawing overlays & performance stats
│   ├── models/
│   │   └── yolov8n.pt                 # Pre-trained YOLOv8 weights (auto-downloaded)
│   ├── videos/                        # Input video samples
│   ├── outputs/                       # Saved output recordings & logs
│   ├── assets/                        # Demo assets
│   ├── tests/                         # Unit tests
│   ├── requirements.txt               # Object tracking-specific dependencies
│   ├── README.md                      # CV project-specific documentation
│   └── .gitignore
│
├── docs/                              # Internship Documentation & Templates
│   ├── Project_Report_Template.md     # Template for final submission report
│   ├── Installation_Guide.md          # Comprehensive step-by-step setup guide
│   └── Internship_Submission_Checklist.md # Submission checklist
│
├── requirements_master.txt            # Unified environment requirements
├── LICENSE                            # MIT License
└── README.md                          # Master README (this file)
```

---

## Quick Start

### 1. Prerequisites
- Python 3.11 or higher installed on your system.
- Webcam (optional, for real-time video tracking).

### 2. Environment Setup
Create a virtual environment and install all dependencies using the master requirements file:

```bash
# Clone or navigate to the workspace
cd CodeAlpha_AI_Internship

# Create a virtual environment
python -m venv venv

# Activate virtual environment
# On Windows (CMD/PowerShell)
venv\Scripts\activate
# On Linux/macOS
source venv/bin/activate

# Install all workspace dependencies
pip install -r requirements_master.txt
```

### 3. Running the Projects

- **FAQ Chatbot**:
  ```bash
  cd FAQ_Chatbot
  streamlit run app.py
  ```

- **Object Detection & Tracking**:
  ```bash
  cd Object_Detection_Tracking
  python main.py --source 0  # 0 for webcam, or path/to/video.mp4
  ```

---

## Detailed Documentation
Refer to the `docs/` folder for installation guides and templates:
- [Installation Guide](docs/Installation_Guide.md)
- [Project Report Template](docs/Project_Report_Template.md)
- [Internship Submission Checklist](docs/Internship_Submission_Checklist.md)

---

## License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
