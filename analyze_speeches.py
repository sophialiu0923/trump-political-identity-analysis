import csv
import re
from pathlib import Path
from collections import Counter

def extract_body(content):
    parts = content.split("---", 2)

    if len(parts) < 3:
        return ""

    body = parts[2].strip()
    return body

PROJECT_DIR = Path(__file__).resolve().parent

INVENTORY_FILE = PROJECT_DIR / "outputs" / "tables" / "speech_inventory.csv"
TRANSCRIPT_DIR = PROJECT_DIR / "data" / "transcripts"
OUTPUT_DIR = PROJECT_DIR / "outputs" / "tables"

print("Project directory:", PROJECT_DIR)
print("Inventory file:", INVENTORY_FILE)
print("Transcript directory:", TRANSCRIPT_DIR)

print("Inventory exists:", INVENTORY_FILE.exists())
print("Transcript directory exists:", TRANSCRIPT_DIR.exists())
print("Output directory exists:", OUTPUT_DIR.exists())


with open(INVENTORY_FILE, "r", encoding="utf-8", newline="") as file:
    reader = csv.DictReader(file)
    speeches = list(reader)

# Count how many transcript files exist
existing_files = 0
missing_files = []

for speech in speeches:
    filename = speech["filename"]
    transcript_path = TRANSCRIPT_DIR / filename

    if transcript_path.exists():
        existing_files += 1
    else:
        missing_files.append(filename)

print("Files found:", existing_files)
print("Files missing:", len(missing_files))
print("Missing filenames:", missing_files)

# Extract speech bodies
extracted_speeches = []
empty_bodies = []

for speech in speeches:
    filename = speech["filename"]
    transcript_path = TRANSCRIPT_DIR / filename

    content = transcript_path.read_text(encoding="utf-8")
    body = extract_body(content)

    if body:
        extracted_speeches.append({
            "date": speech["date"],
            "title": speech["title"],
            "filename": filename,
            "body": body
        })
    else:
        empty_bodies.append(filename)

print("Successfully extracted:", len(extracted_speeches))
print("Empty or invalid bodies:", len(empty_bodies))
print("Files with empty bodies:", empty_bodies)


# Clean text and count word frequencies
word_frequency_rows = []

for speech in extracted_speeches:
    text = speech["body"].lower()

    words = re.findall(r"[a-z]+(?:'[a-z]+)*", text)

    word_counts = Counter(words)
    total_words = len(words)

    for word, count in word_counts.items():
        word_frequency_rows.append({
            "date": speech["date"],
            "title": speech["title"],
            "filename": speech["filename"],
            "word": word,
            "count": count,
            "total_words": total_words,
            "normalized_frequency": round(count / total_words * 1000, 4)
        })

print("Total frequency rows:", len(word_frequency_rows))
print("First frequency row:", word_frequency_rows[0])


# Save word frequency results
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / "word_frequency_by_speech.csv"

fieldnames = [
    "date",
    "title",
    "filename",
    "word",
    "count",
    "total_words",
    "normalized_frequency"
]

with open(OUTPUT_FILE, "w", encoding="utf-8", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(word_frequency_rows)

print("Saved frequency file:", OUTPUT_FILE)
print("Saved frequency rows:", len(word_frequency_rows))


# Validate the saved frequency file
with open(OUTPUT_FILE, "r", encoding="utf-8", newline="") as file:
    reader = csv.DictReader(file)
    saved_rows = list(reader)

print("Saved data rows:", len(saved_rows))
print("Saved field names:", reader.fieldnames)
print("First saved row:", saved_rows[0])


# Check word frequency data
invalid_counts = []
invalid_frequencies = []

for row in saved_rows:
    count = int(row["count"])
    total_words = int(row["total_words"])
    frequency = float(row["normalized_frequency"])

    if count < 1 or total_words < count:
        invalid_counts.append(row)

    expected_frequency = round(count / total_words * 1000, 4)

    if frequency != expected_frequency:
        invalid_frequencies.append(row)

print("Invalid count rows:", len(invalid_counts))
print("Invalid frequency rows:", len(invalid_frequencies))