from flask import Flask, render_template, request, jsonify
from ir_engine import IRSystem
import os

app = Flask(__name__)

# BUILD INDEX ONCE
ir = IRSystem(pdf_dir="asset")

@app.route("/", methods=["GET", "POST"])
def index():
    results = []
    query = ""
    
    if request.method == "POST":
        query = request.form.get("query", "").strip()
        if query:
            results = ir.search(query, top_k=10)
    
    # Get list of all documents
    all_docs = ir.doc_names
    
    return render_template("index.html", results=results, query=query, all_docs=all_docs)

@app.route("/preview/<filename>", methods=["GET"])
def get_preview(filename):
    """API endpoint to get PDF preview text"""
    # Security: sanitize filename to prevent directory traversal
    filename = os.path.basename(filename)
    
    # Check if file exists in the IRSystem's pdf_dir
    filepath = os.path.join(ir.pdf_dir, filename)
    if not os.path.exists(filepath) or not filename.lower().endswith(".pdf"):
        return jsonify({"error": "File not found"}), 404

    preview = ir.get_preview(filename)
    return jsonify({"preview": preview, "filename": filename})

if __name__ == "__main__":
    app.run(debug=True)
