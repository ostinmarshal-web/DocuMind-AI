
from backend.ingestion.document_loader import load_pdf

# Path to our sample PDF
file_path = "data/documents/sample.pdf"

# Load the PDF
documents = load_pdf(file_path)

# Display the extracted information
print("Total Pages:", len(documents))

for index, document in enumerate(documents):
    print(f"\nPage {index + 1}")
    print("Metadata:", document.metadata)
    print("Content:", document.page_content[:500])
