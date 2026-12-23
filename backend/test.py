from pdf_processing import extract_pages, chunk_pages

pages = extract_pages("Sound.pdf")
chunks = chunk_pages(pages)

print("Pages:", len(pages))
print("Chunks:", len(chunks))
print("Largest chunk (words):", max(len(c["text"].split()) for c in chunks))

print("\n--- First chunk ---")
print(chunks[0]["text"])

# check the overlap between the first two chunks
a = chunks[0]["text"].split()
b = chunks[1]["text"].split()
print("\nOverlap works:", a[-30:] == b[:30])