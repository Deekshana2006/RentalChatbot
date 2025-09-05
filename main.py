import gradio as gr
import pdfplumber
from docx import Document
import ollama   # ✅ correct import

# ------------------------------
# Document Parsers
# ------------------------------
def extract_text_from_pdf(pdf_path):
    text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            if page.extract_text():
                text += page.extract_text() + "\n"
    return text.strip()

def extract_text_from_docx(docx_path):
    doc = Document(docx_path)
    text = "\n".join([p.text for p in doc.paragraphs if p.text.strip()])
    return text.strip()

# ------------------------------
# Ask Ollama
# ------------------------------
def ask_rental_question(document_text, question):
    prompt = f"""
    You are an expert in explaining rental agreements.
    Use the following rental agreement text to answer the tenant's question clearly and concisely.

    Rental Agreement:
    {document_text}

    Question: {question}
    Answer:
    """
    # ✅ Correct way to call Ollama
    response = ollama.chat(
        model="llama2",   # make sure you pulled this model with: ollama pull llama2
        messages=[
            {"role": "system", "content": "You are a helpful rental agreement assistant."},
            {"role": "user", "content": prompt}
        ],
        stream=False
    )
    # Print to console for debugging
    print("DEBUG - Ollama raw response:", response)

    return response["message"]["content"].strip()


    # ------------------------------
# Gradio Interface Function
# ------------------------------
def chatbot_interface(file, question):
    if not file:
        return "Please upload a rental agreement file."

    if file.name.endswith(".pdf"):
        text = extract_text_from_pdf(file.name)
    elif file.name.endswith(".docx"):
        text = extract_text_from_docx(file.name)
    else:
        return "Unsupported file type! Please upload a PDF or DOCX."

    if not text:
        return "Could not extract text from the document. Try another file."

    return ask_rental_question(text, question)

# ------------------------------
# Launch Gradio App
# ------------------------------
demo = gr.Interface(
    fn=chatbot_interface,
    inputs=[
        gr.File(label="Upload Rental Agreement", file_types=[".pdf", ".docx"]),
        gr.Textbox(label="Ask a Question", placeholder="e.g., What is the monthly rent?")
    ],
    outputs=gr.Textbox(label="Answer"),
    title="📑 Rental Agreement Explainer Chatbot",
    description="Upload a rental agreement (PDF/DOCX) and ask questions about rent, deposit, termination, etc."
)

if __name__ == "__main__":
    demo.launch()

