import csv, re
from pathlib import Path

base_dir = Path(__file__).resolve().parent
INPUT_CSV = base_dir / "fullstack_ai_security.csv"
OUTPUT_CSV = base_dir / "slr_deduped_tagged.csv"

LAYERS = {
    "01_Frontend_UI": ["frontend", "front-end", "xss", "output handling", "browser", "javascript", "react", "next.js", "ui", "chatbot", "human-in-the-loop"],
    "02_Backend_API_Agent": ["backend", "back-end", "api", "microservice", "prompt injection", "guardrail", "mcp", "model context protocol", "agent", "access control", "bola", "idor", "authentication", "authorization", "sql injection", "ssrf", "php", "java"],
    "03_Vector_RAG_Data": ["rag", "retrieval-augmented", "vector", "embedding", "privacy", "pii", "anonymization", "encryption", "knowledge base", "data leakage", "exfiltration"],
    "04_CICD_DevSecOps": ["ci/cd", "devsecops", "devops", "github actions", "static analysis", "sast", "dast", "fuzzing", "pipeline", "sdlc", "code review", "repair", "supply chain"]
}

with open(INPUT_CSV, encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))

seen_doi, seen_title, clean_rows = set(), set(), []
books_dropped, dupes_dropped = 0, 0

for r in rows:
    if r.get("Item Type", "") in ("book", "bookSection"):
        books_dropped += 1
        continue
    doi = (r.get("DOI") or "").strip().lower()
    title_norm = re.sub(r"[^a-z0-9]", "", (r.get("Title") or "").lower())
    if (doi and doi in seen_doi) or (title_norm and title_norm in seen_title):
        dupes_dropped += 1
        continue
    if doi: seen_doi.add(doi)
    if title_norm: seen_title.add(title_norm)

    blob = f"{r.get('Title','')} {r.get('Abstract Note','')} {r.get('Manual Tags','')}".lower()
    matched_layers = [k for k, kws in LAYERS.items() if any(kw in blob for kw in kws)]
    clean_rows.append({
        "Key": r.get("Key", ""),
        "Year": r.get("Publication Year", ""),
        "Item_Type": r.get("Item Type", ""),
        "Authors": r.get("Author", ""),
        "Title": r.get("Title", ""),
        "Venue": r.get("Publication Title", ""),
        "DOI": r.get("DOI", ""),
        "URL": r.get("Url", ""),
        "FullStack_Layers": "; ".join(matched_layers) if matched_layers else "General_AI_Security",
        "Screening_Decision": "PENDING",
        "Abstract": r.get("Abstract Note", "")
    })

with open(OUTPUT_CSV, "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=list(clean_rows[0].keys()))
    writer.writeheader()
    writer.writerows(clean_rows)

print(f"PRISMA Identification: {len(rows)} records")
print(f"Excluded Books/Chapters: {books_dropped}")
print(f"Duplicates Removed: {dupes_dropped}")
print(f"Unique Peer-Reviewed Papers to Screen: {len(clean_rows)} -> Saved to {OUTPUT_CSV.name}")
