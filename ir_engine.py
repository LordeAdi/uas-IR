import os
import math
import re
import PyPDF2

# ================= STOPWORDS =================
def load_stopwords(path="stopwords.txt"):
    # Resolve path relative to this file if it's not absolute
    if not os.path.isabs(path):
        base = os.path.dirname(__file__)
        path = os.path.join(base, path)

    try:
        with open(path, encoding="utf-8") as f:
            return set(w.strip() for w in f if w.strip())
    except FileNotFoundError:
        # If stopwords file not found, return empty set but notify
        print(f"⚠ stopwords file not found at '{path}', continuing with empty stopword set")
        return set()

STOPWORDS = load_stopwords()

# ================= PREPROCESS =================
def preprocess(text):
    text = text.lower()
    text = re.sub(r"[^a-zA-Z\s]", " ", text)
    tokens = text.split()
    return [t for t in tokens if t not in STOPWORDS and len(t) > 2]

# ================= PDF READER =================
def read_pdf(path, max_pages=2):
    try:
        reader = PyPDF2.PdfReader(path)
        text = ""
        for i in range(min(max_pages, len(reader.pages))):
            extracted = reader.pages[i].extract_text()
            if extracted:
                text += extracted + " "
        return text.strip()
    except Exception as e:
        print(f"Error reading {path}: {e}")
        return ""

# ================= PDF PREVIEW =================
def get_pdf_preview(path, max_chars=300):
    """Extract first 300 characters from PDF (abstract or first paragraph)"""
    try:
        reader = PyPDF2.PdfReader(path)
        if len(reader.pages) == 0:
            return "No content available"
        
        text = reader.pages[0].extract_text() or ""
        # Clean up text
        text = re.sub(r'\s+', ' ', text).strip()
        
        # Return first max_chars
        if len(text) > max_chars:
            return text[:max_chars] + "..."
        return text
    except Exception as e:
        return f"Could not extract preview: {str(e)}"

# ================= IR SYSTEM =================
class IRSystem:
    def __init__(self, pdf_dir="asset"):
        self.doc_names = []
        self.docs = []
        self.vocab = set()
        self.idf = {}
        self.tfidf = []
        # Normalize pdf_dir to an absolute path relative to this module
        if not os.path.isabs(pdf_dir):
            base = os.path.dirname(__file__)
            pdf_dir = os.path.join(base, pdf_dir)
        self.pdf_dir = pdf_dir

        # number of documents (populated after load)
        self.N = 0

        self._load_docs(pdf_dir)
        self._build_index()
        
        print(f"✓ Loaded {len(self.doc_names)} PDFs")
        print(f"✓ Vocabulary size: {len(self.vocab)} terms")

    def _load_docs(self, pdf_dir):
        """Load and tokenize all PDF documents"""
        if not os.path.exists(pdf_dir):
            print(f"✗ Directory '{pdf_dir}' not found!")
            return
            
        for file in os.listdir(pdf_dir):
            if file.endswith(".pdf"):
                filepath = os.path.join(pdf_dir, file)
                text = read_pdf(filepath)
                
                if not text:
                    print(f"⚠ Warning: {file} is empty")
                    continue
                    
                tokens = preprocess(text)
                
                if tokens:
                    self.docs.append(tokens)
                    self.doc_names.append(file)
                    self.vocab.update(tokens)
            # continue loop
        # set N after loading
        self.N = len(self.docs)

    def _build_index(self):
        """Build TF-IDF index for all documents"""
        if not self.docs:
            print("✗ No documents loaded!")
            return

        N = self.N

        # Document Frequency (DF)
        df = {}
        for term in self.vocab:
            df[term] = sum(1 for doc in self.docs if term in doc)

        # Inverse Document Frequency (IDF)
        # Add a small smoothing so idf never becomes zero; keep values positive
        self.idf = {}
        for term in self.vocab:
            # df[term] should be at least 1 here
            self.idf[term] = math.log((N + 1) / (df[term] + 1)) + 1

        # Term Frequency-Inverse Document Frequency (TF-IDF)
        self.tfidf = []
        for doc in self.docs:
            vec = {}
            
            # Count term frequencies
            for term in doc:
                vec[term] = vec.get(term, 0) + 1
            
            # Normalize TF and multiply by IDF
            doc_len = len(doc)
            if doc_len > 0:
                for term in vec:
                    tf = vec[term] / doc_len
                    vec[term] = tf * self.idf[term]
            
            self.tfidf.append(vec)

    def _cosine_similarity(self, q_vec, d_vec):
        """Calculate cosine similarity between query and document vectors"""
        # Dot product
        dot = sum(q_vec.get(t, 0) * d_vec.get(t, 0) for t in q_vec)
        
        # Magnitudes
        mag_q = math.sqrt(sum(v*v for v in q_vec.values()))
        mag_d = math.sqrt(sum(v*v for v in d_vec.values()))
        
        if mag_q == 0 or mag_d == 0:
            return 0.0
        
        return dot / (mag_q * mag_d)

    def search(self, query, top_k=10):
        """Search for documents matching the query"""
        if not self.docs:
            return []
        
        # Preprocess query
        q_tokens = preprocess(query)
        if not q_tokens:
            return []
        # Build query vector using term-frequency * IDF (and normalize)
        q_vec = {}
        for t in q_tokens:
            if t in self.idf:
                q_vec[t] = q_vec.get(t, 0) + 1

        # If none of the query tokens are in the index, return empty (no match)
        if not q_vec:
            return []

        # Convert to TF-IDF style weights (normalized by query length)
        q_len = sum(q_vec.values())
        for t in list(q_vec.keys()):
            tf = q_vec[t] / q_len
            q_vec[t] = tf * self.idf.get(t, 1.0)
        
        # Calculate similarity scores
        scores = []
        for i, d_vec in enumerate(self.tfidf):
            score = self._cosine_similarity(q_vec, d_vec)
            scores.append((self.doc_names[i], score, i))
        
        # Sort by score descending
        scores.sort(key=lambda x: x[1], reverse=True)

        # Return top_k results (filter out zero scores)
        out = [(name, score) for name, score, _ in scores if score > 0]
        return out[:top_k]
    
    def get_preview(self, pdf_filename):
        """Get preview text for a specific PDF"""
        filepath = os.path.join(self.pdf_dir, pdf_filename)
        return get_pdf_preview(filepath)