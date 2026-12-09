from pypdf import PdfReader


RESUME_FILES = [
    "data/documents/a0c98f44a19540da9f1ec89dfe5f14d1_M_Balavignesh_Resume.pdf",
    "data/documents/a41c6b9e8bb144f39ebd52f094b668e8_Ostin_Marshal AI Resume.pdf"
]


for file_path in RESUME_FILES:

    print("\n" + "=" * 80)
    print("DOCUMENT:", file_path)
    print("=" * 80)

    reader = PdfReader(file_path)

    for page_number, page in enumerate(reader.pages, start=1):

        text = page.extract_text()

        print(f"\n--- PAGE {page_number} ---")
        print(text if text else "No text extracted from this page.")