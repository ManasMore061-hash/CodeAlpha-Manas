# CodeAlpha AI Internship Submission Checklist

Use this checklist to ensure your project submission meets CodeAlpha AI Internship evaluation criteria before submitting your final workspace.

---

## 1. General Repository Hygiene
- [ ] Master `requirements_master.txt` installs all dependencies without conflicts.
- [ ] No temporary files, `.pyc`, or `__pycache__` directories are checked in.
- [ ] `.gitignore` is properly configured for each project.
- [ ] Code is PEP8-compliant and free of syntax/linting errors.
- [ ] No placeholder `TODO` stubs or non-functional mock code.

## 2. FAQ Chatbot Verification
- [ ] NLTK data (`punkt`, `stopwords`, `wordnet`) is downloaded programmatically on first run.
- [ ] Text preprocessing pipeline removes stopwords, lowercases, and tokenizes correctly.
- [ ] Streamlit interface runs and correctly manages stateful chat history.
- [ ] Confidence threshold configuration is accessible in the sidebar.
- [ ] Matches are retrieved based on cosine similarity and display correct confidence scores.
- [ ] Fallback response is served when query confidence is lower than the set threshold.

## 3. Object Detection & Tracking Verification
- [ ] YOLOv8 model file (`yolov8n.pt`) downloads automatically if missing.
- [ ] Bounding boxes, tracker IDs, and class labels are drawn neatly over each frame.
- [ ] Tracking ID persists on the same target throughout the camera view.
- [ ] FPS and detection metrics are computed and overlayed on screen in real time.
- [ ] Videos record correctly and are outputted to `outputs/` folder.
- [ ] Command line argument parsing handles webcam (`0`) and video paths.

## 4. Documentation & Report
- [ ] Root `README.md` and project-specific `README.md` files are fully completed.
- [ ] Submission report completed based on `docs/Project_Report_Template.md`.
- [ ] Code comments explain core algorithms (preprocessing, similarity matching, tracking association).
