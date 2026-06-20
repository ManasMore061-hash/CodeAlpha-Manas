# NLP-Based FAQ Chatbot

A production-grade FAQ retrieval system built with Streamlit, NLTK, and Scikit-Learn. It utilizes TF-IDF Vectorization and Cosine Similarity to find the best match for user queries against an FAQ knowledge base.

---

## Features
- **Modern Streamlit Dashboard**: Clean, responsive, stateful chat history interface.
- **NLTK Text Processing**: Custom tokenizer, lowercase filter, stopword removal, and lemmatization pipeline.
- **Dynamic Matching Engine**: Fast TF-IDF vector fitting and similarity distance calculation.
- **Confidence Diagnostics**: Real-time confidence score visualization and category tag display.
- **Fallback Guardrails**: Configurable confidence threshold to trigger fallback response when matches are weak.

---

## Folder Structure
```text
FAQ_Chatbot/
│
├── faq_data/
│   └── faq.json          # FAQ Dataset (JSON format)
│
├── app.py                # Streamlit Web App Interface
├── chatbot.py            # Cosine similarity and retrieval engine
├── preprocessing.py      # NLTK Text Preprocessing pipeline
│
├── assets/               # Folder for screenshots or icons
├── models/               # Directory for serializing model vectors
├── tests/                # Unit/Integration testing suite
│
├── README.md             # Project README
├── requirements.txt      # Project dependencies
└── .gitignore            # Git ignore pattern
```

---

## Installation Steps
1. Navigate to the project directory:
   ```bash
   cd FAQ_Chatbot
   ```
2. Setup virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: .\venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

---

## Usage Instructions
Run the application using Streamlit:
```bash
streamlit run app.py
```
Use the sidebar slider to control the **Confidence Threshold**. If a query matches with a similarity score below this threshold, a fallback message is served.

---

## Screenshots Section
*(Add screenshots demonstrating the chatbot conversation, the sidebar parameters, and confidence diagnostics here)*

---

## Future Improvements
1. **Semantic Search**: Integrate Sentence Transformers (e.g. BERT/MiniLM) for dense semantic vector embeddings.
2. **Context-Aware Dialogue**: Maintain user intent and conversational state across multi-turn queries.
3. **Database Integration**: Connect to PostgreSQL or MongoDB for dynamic FAQ dataset updates.
