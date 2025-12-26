# IR Search Engine - Information Retrieval System

A lightweight web-based search engine for PDF documents using **TF-IDF** (Term Frequency-Inverse Document Frequency) with **Cosine Similarity** ranking. Similar to a bootleg Google, but for your local PDF collection.

## Features

✅ **TF-IDF Indexing** — Automatically indexes all PDFs in the `asset/` folder  
✅ **Cosine Similarity Ranking** — Ranks documents by relevance score (0.0 to 1.0)  
✅ **Custom Stopwords** — Filters common words using `stopwords.txt`  
✅ **PDF Preview** — Click "Preview" to see the first 300 characters of each document  
✅ **Web Interface** — Clean Flask-based UI for easy searching  

## Installation

### 1. Prerequisites
- **Python 3.7+** (recommended: 3.10 or later)
- **pip** (Python package manager)

### 2. Clone/Download the Project
```bash
cd path/to/uas_IR
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### What Gets Installed?
- **Flask 3.1.2** — Web framework for the UI
- **PyPDF2 3.0.1** — PDF text extraction
- **Werkzeug 3.1.4** — WSGI utilities for Flask
- **Jinja2 3.1.2** — HTML template engine

All dependencies are lightweight and commonly used in Python web development.

## Project Structure

```
uas_IR/
├── app.py                 # Flask web application
├── ir_engine.py           # TF-IDF indexing & search engine
├── requirements.txt       # Python dependencies (THIS FILE)
├── stopwords.txt          # List of words to ignore during indexing
├── asset/                 # Folder with PDF documents (required)
│   └── *.pdf              # Your PDF files go here
├── templates/
│   ├── index.html         # Main search UI
│   └── document.html      # (optional) Document viewer
├── static/
│   └── styling.css        # CSS styling for the web interface
└── __pycache__/           # Cached Python files (auto-generated)
```

## How It Works

### 1. **Indexing Phase** (automatic on startup)
- Reads all `.pdf` files from the `asset/` folder
- Extracts text from first 2 pages of each PDF
- Tokenizes text and removes stopwords
- Builds a **TF-IDF index** for all documents

### 2. **Search Phase** (when user submits query)
- Preprocesses query (lowercase, remove special chars, filter stopwords)
- Converts query to TF-IDF vector
- Computes **cosine similarity** between query and each document
- Ranks documents by similarity score (highest = most relevant)

### 3. **Preview Phase** (when user clicks "Preview")
- Extracts first ~300 characters from the PDF's first page
- Displays as plain text for quick preview

## Usage

### Start the Server

```bash
python app.py
```

You should see:
```
✓ Loaded 15 PDFs
✓ Vocabulary size: 3135 terms
 * Running on http://127.0.0.1:5000
```

### Open in Browser

Visit: **http://127.0.0.1:5000** or **http://localhost:5000**

### Search

1. Type keywords in the search box (e.g., "e-learning", "machine learning")
2. Click **"Cari"** (Search)
3. Results appear with **scores** (0.0 to 1.0)
   - **Score 1.0** = Perfect match
   - **Score 0.5** = Good match
   - **Score 0.1** = Weak match
4. Click **"Preview"** to see the first ~300 characters

## Configuration

### Add or Change PDFs
1. Add PDF files to the `asset/` folder
2. Restart the Flask server (`python app.py`)
3. The index will automatically rebuild

### Customize Stopwords
Edit `stopwords.txt` to add or remove common words that should be ignored during indexing.

Example stopwords:
```
the
a
is
and
or
...
```

## Troubleshooting

### ❌ "No documents loaded"
- Check that the `asset/` folder exists
- Ensure PDF files are in `asset/` (not in subfolders)
- Check file permissions

### ❌ "No results" for a valid query
- The query words might be in the stopwords list — edit `stopwords.txt`
- Query words might be too rare (appear in < 1 document)
- Try shorter, more common terms

### ❌ "ModuleNotFoundError: No module named 'Flask'"
- Run: `pip install -r requirements.txt`
- Check that you're in the correct Python environment

## Advanced Notes

### TF-IDF Formula
For each term `t` in document `d`:
```
TF-IDF(t, d) = (Term Frequency) × log(Total Docs / Docs with term)
```

### Cosine Similarity Formula
```
similarity(query, doc) = (query · doc) / (||query|| × ||doc||)
```
Where `·` is dot product and `||...||` is vector magnitude.

### Why These Algorithms?
- **TF-IDF** — Balances term frequency with rarity (rare terms score higher)
- **Cosine Similarity** — Measures angle between vectors, ranges 0–1, works well for text

## Performance Notes

- Indexing: ~500ms–2s per PDF (depends on size)
- Search: <100ms for typical queries
- Memory: ~50MB per 100 PDFs

For 15 PDFs: ✓ Fast and lightweight

## Deployment (Optional)

For production use with multiple concurrent users, use **Gunicorn**:

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

This runs the app on port 5000 with 4 worker processes.

## License & Credits

Created for educational purposes. Built with Flask, PyPDF2, and TF-IDF ranking.

## Questions?

If something doesn't work:
1. Check `requirements.txt` is installed: `pip list`
2. Ensure PDFs are in `asset/` folder
3. Check the terminal output for error messages
4. Verify Python 3.7+ is installed: `python --version`

---

**Happy searching!** 🔍
