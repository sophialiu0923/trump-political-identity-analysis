# Import analysis tools and define the project directory
import re
import csv
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

PROJECT_DIR = Path(__file__).resolve().parent


# Load the formal speech inventory

INVENTORY_PATH = PROJECT_DIR / "outputs" / "tables" / "speech_inventory.csv"

with open(INVENTORY_PATH, "r", encoding="utf-8", newline="") as file:
    reader = csv.DictReader(file)
    speeches = list(reader)

print("Inventory path:", INVENTORY_PATH)
print("Inventory file exists:", INVENTORY_PATH.exists())
print("Number of records:", len(speeches))
print("First record:", speeches[0] if speeches else "Inventory is empty")


# Define the directory containing the local source transcripts

TRANSCRIPT_DIR = PROJECT_DIR / "data" / "transcripts"

print("Transcript directory:", TRANSCRIPT_DIR)
print("Transcript directory exists:", TRANSCRIPT_DIR.exists())
print("Transcript directory is a folder:", TRANSCRIPT_DIR.is_dir())


# Read the selected speech transcripts

speech_records = []

for speech in speeches:
    filename = speech["filename"]
    speech_path = TRANSCRIPT_DIR / filename

    if not speech_path.exists():
        print("Missing file:", filename)
        continue

    content = speech_path.read_text(encoding="utf-8")

    speech_records.append({
        "date": speech["date"],
        "title": speech["title"],
        "filename": filename,
        "content": content
    })

print("Number of speeches loaded:", len(speech_records))
print("First speech filename:", speech_records[0]["filename"] if speech_records else "No speeches loaded")
print("First speech content length:", len(speech_records[0]["content"]) if speech_records else 0)


# Extract speech bodies and identify empty documents

def extract_body(content):
    parts = content.split("---", 2)

    if len(parts) < 3:
        return content.strip()

    body = parts[2].strip()
    return body


empty_speeches = []

for speech in speech_records:
    body = extract_body(speech["content"])
    speech["content"] = body

    if not body:
        empty_speeches.append(speech["filename"])

print("Number of speeches processed:", len(speech_records))
print("Number of empty speeches:", len(empty_speeches))
print("Empty speech filenames:", empty_speeches)
print("First speech body length:", len(speech_records[0]["content"]) if speech_records else 0)


# Lowercase the text and tokenize English words

for speech in speech_records:
    text = speech["content"].lower()
    words = re.findall(r"[a-z]+(?:'[a-z]+)*", text)

    speech["words"] = words

print("Number of speeches processed:", len(speech_records))
print("First speech word count:", len(speech_records[0]["words"]) if speech_records else 0)
print("First 20 words:", speech_records[0]["words"][:20] if speech_records else [])


# Prepare the documents for TF-IDF analysis

documents = []

for speech in speech_records:
    documents.append(speech["content"])

print("Number of documents:", len(documents))
print("Number of speech records:", len(speech_records))
print("First document length:", len(documents[0]) if documents else 0)



# Configure stop words and build the TF-IDF matrix

stop_words = list(ENGLISH_STOP_WORDS)

# Retain personal pronouns relevant to the research question
words_to_keep = [
    "i", "me", "my", "mine",
    "you", "your", "yours",
    "we", "us", "our", "ours",
    "they", "them", "their", "theirs",
    "he", "him", "his", "she", "her", "hers"
]

for word in words_to_keep:
    if word in stop_words:
        stop_words.remove(word)

vectorizer = TfidfVectorizer(
    token_pattern=r"(?u)\b[a-zA-Z]+(?:'[a-zA-Z]+)*\b",
    stop_words=stop_words
)

tfidf_matrix = vectorizer.fit_transform(documents)

feature_names = vectorizer.get_feature_names_out()

print("Number of documents:", tfidf_matrix.shape[0])
print("Number of terms:", tfidf_matrix.shape[1])
print("Matrix shape:", tfidf_matrix.shape)
print("Vocabulary size:", len(feature_names))
print("First 20 terms:", feature_names[:20])


# Inspect TF-IDF weights for the first speech

first_speech_weights = tfidf_matrix[0].toarray()[0]

print("Number of weights:", len(first_speech_weights))
print("First 20 weights:", first_speech_weights[:20])


# Identify the 20 highest-weighted terms in the first speech

word_weights = []

for index, weight in enumerate(first_speech_weights):
    word = feature_names[index]
    if weight > 0:
        word_weights.append((word, weight))

top_20_words = sorted(
    word_weights,
    key=lambda item: item[1],
    reverse=True
)[:20]

print("Top 20 TF-IDF terms in the first speech:")

for word, weight in top_20_words:
    print(word, weight)


# Export non-zero TF-IDF weights for all speeches

output_dir = PROJECT_DIR / "outputs" / "tables"
output_dir.mkdir(parents=True, exist_ok=True)

tfidf_output_path = output_dir / "tfidf_by_speech.csv"

with open(tfidf_output_path, "w", newline="", encoding="utf-8-sig") as csvfile:
    fieldnames = ["date", "title", "filename", "term", "tfidf"]
    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
    writer.writeheader()

    for speech_index, speech in enumerate(speech_records):
        speech_row = tfidf_matrix[speech_index]
        nonzero_columns = speech_row.nonzero()[1]
        speech_weights = speech_row.toarray()[0]

        for column_index in nonzero_columns:
            writer.writerow({
                "date": speech["date"],
                "title": speech["title"],
                "filename": speech["filename"],
                "term": feature_names[column_index],
                "tfidf": speech_weights[column_index]
            })

print("TF-IDF output saved to:", tfidf_output_path)
print("Number of speeches processed:", len(speech_records))


# Validate the exported TF-IDF table

with open(tfidf_output_path, "r", newline="", encoding="utf-8-sig") as csvfile:
    reader = csv.DictReader(csvfile)
    tfidf_records = list(reader)

required_fields = ["date", "title", "filename", "term", "tfidf"]

print("Number of TF-IDF records:", len(tfidf_records))
print("CSV fields:", reader.fieldnames)

all_fields_present = all(
    field in reader.fieldnames for field in required_fields
)

print("Required fields present:", all_fields_present)

unique_speeches = set(
    record["filename"] for record in tfidf_records
)

print("Number of speeches in exported data:", len(unique_speeches))

empty_fields = sum(
    1
    for record in tfidf_records
    if any(not record[field].strip() for field in required_fields)
)

print("Records with empty fields:", empty_fields)


# Compare the TF-IDF weight of "people" across speeches

people_records = []

for record in tfidf_records:
    if record["term"] == "people":
        people_records.append({
            "date": record["date"],
            "title": record["title"],
            "filename": record["filename"],
            "tfidf": float(record["tfidf"])
        })

people_records = sorted(
    people_records,
    key=lambda record: record["tfidf"],
    reverse=True
)

print("Number of speeches containing people:", len(people_records))
print("Top 10 records by TF-IDF weight for people:")

for record in people_records[:10]:
    print(
        record["date"],
        record["filename"],
        record["tfidf"]
    )




# Extract keyword-in-context (KWIC) records

keywords = ["people", "we", "our", "they", "them", "American"]

multi_keyword_kwic_records = []
context_window = 200

for speech in speech_records:
    body = extract_body(speech["content"])

    for keyword_to_find in keywords:
        pattern = r"\b" + keyword_to_find + r"\b"

        for match in re.finditer(pattern, body, re.IGNORECASE):
            start = match.start()
            end = match.end()

            left_start = max(0, start - context_window)
            right_end = min(len(body), end + context_window)

            left_context = body[left_start:start].replace("\n", " ").strip()
            keyword = body[start:end]
            right_context = body[end:right_end].replace("\n", " ").strip()

            multi_keyword_kwic_records.append({
                "date": speech["date"],
                "title": speech["title"],
                "filename": speech["filename"],
                "left_context": left_context,
                "keyword": keyword,
                "right_context": right_context
            })

multi_keyword_output_path = (
    PROJECT_DIR / "outputs" / "tables" / "multi_keyword_kwic.csv"
)

with open(multi_keyword_output_path,"w",newline="",encoding="utf-8-sig") as csvfile:
    fieldnames = [
        "date",
        "title",
        "filename",
        "left_context",
        "keyword",
        "right_context"
    ]

    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(multi_keyword_kwic_records)

print("Keywords analyzed:", keywords)
print("Number of KWIC records:", len(multi_keyword_kwic_records))
print("KWIC output saved to:", multi_keyword_output_path)

for record in multi_keyword_kwic_records[:10]:
    print(
        record["date"],
        "|",
        record["title"],
        "|",
        record["filename"],
        "|",
        record["left_context"],
        "[",
        record["keyword"],
        "]",
        record["right_context"]
    )




# Validate the KWIC output

with open(multi_keyword_output_path,"r",newline="",encoding="utf-8-sig") as csvfile:
    reader = csv.DictReader(csvfile)
    multi_keyword_validation_records = list(reader)
    multi_keyword_fields = reader.fieldnames

required_multi_keyword_fields = [
    "date",
    "title",
    "filename",
    "left_context",
    "keyword",
    "right_context"
]

print(
    "Number of KWIC records:",
    len(multi_keyword_validation_records)
)
print("CSV fields:", multi_keyword_fields)

all_multi_keyword_fields_present = all(
    field in multi_keyword_fields
    for field in required_multi_keyword_fields
)
print(
    "Required fields present:",
    all_multi_keyword_fields_present
)

empty_metadata_records = [
    record
    for record in multi_keyword_validation_records
    if any(
        not record[field].strip()
        for field in ["date", "title", "filename", "keyword"]
    )
]
print(
    "Records with empty metadata fields:",
    len(empty_metadata_records)
)

empty_context_records = [
    record
    for record in multi_keyword_validation_records
    if not record["left_context"].strip()
    or not record["right_context"].strip()
]
print(
    "Records with an empty context side:",
    len(empty_context_records)
)

unique_multi_keyword_speeches = set(
    record["filename"]
    for record in multi_keyword_validation_records
)
print(
    "Number of speeches represented:",
    len(unique_multi_keyword_speeches)
)

long_context_records = [
    record
    for record in multi_keyword_validation_records
    if len(record["left_context"]) > context_window
    or len(record["right_context"]) > context_window
]
print(
    "Records exceeding context window:",
    len(long_context_records)
)

invalid_keyword_records = [
    record
    for record in multi_keyword_validation_records
    if record["keyword"].lower()
    not in {keyword.lower() for keyword in keywords}
]
print(
    "Records with unexpected keywords:",
    len(invalid_keyword_records)
)

print(
    "Record count matches generated data:",
    len(multi_keyword_validation_records)
    == len(multi_keyword_kwic_records)
)



# Display sample contexts for "people" from different speeches

with open(multi_keyword_output_path,"r",newline="",encoding="utf-8-sig") as csvfile:
    reader = csv.DictReader(csvfile)
    people_context_records = [
        record
        for record in reader
        if record["keyword"].lower() == "people"
    ]

selected_people_records = []
seen_filenames = set()

for record in people_context_records:
    if record["filename"] not in seen_filenames:
        selected_people_records.append(record)
        seen_filenames.add(record["filename"])

    if len(selected_people_records) == 5:
        break

for record in selected_people_records:
    print("Date:", record["date"])
    print("Title:", record["title"])
    print("Filename:", record["filename"])
    print("Left context:", record["left_context"])
    print("Keyword:", record["keyword"])
    print("Right context:", record["right_context"])
    print("-" * 50)


# Export the top 10 TF-IDF terms for each speech
tfidf_by_speech = {}

for record in tfidf_records:
    filename = record["filename"]

    if filename not in tfidf_by_speech:
        tfidf_by_speech[filename] = []

    tfidf_by_speech[filename].append({
        "date": record["date"],
        "title": record["title"],
        "filename": filename,
        "term": record["term"],
        "tfidf": float(record["tfidf"])
    })

top_tfidf_records = []

for filename, records in tfidf_by_speech.items():
    sorted_records = sorted(
        records,
        key=lambda item: item["tfidf"],
        reverse=True
    )

    for record in sorted_records[:10]:
        top_tfidf_records.append(record)

top_tfidf_output_path = (
    PROJECT_DIR / "outputs" / "tables" / "top_10_tfidf_terms_by_speech.csv"
)

with open(top_tfidf_output_path,"w",newline="",encoding="utf-8-sig") as csvfile:
    fieldnames = ["date", "title", "filename", "term", "tfidf"]
    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(top_tfidf_records)

print("Number of speeches:", len(tfidf_by_speech))
print("Number of exported records:", len(top_tfidf_records))
print("Output file:", top_tfidf_output_path)



# Read the exported top-term table for validation

top_tfidf_output_path = (
    PROJECT_DIR / "outputs" / "tables" / "top_10_tfidf_terms_by_speech.csv"
)

top_tfidf_records = []

with open(top_tfidf_output_path, "r", newline="", encoding="utf-8-sig") as csvfile:
    reader = csv.DictReader(csvfile)
    for record in reader:
        top_tfidf_records.append(record)



# Check that each speech has exactly 10 exported terms

speech_counts = {}

for record in top_tfidf_records:
    filename = record["filename"]

    if filename not in speech_counts:
        speech_counts[filename] = 0

    speech_counts[filename] += 1

incorrect_count_speeches = []

for filename, count in speech_counts.items():
    if count != 10:
        incorrect_count_speeches.append((filename, count))

empty_field_records = []

for record in top_tfidf_records:
    if any(not record[field].strip() for field in ["date", "title", "filename", "term", "tfidf"]):
        empty_field_records.append(record)

print("Number of exported records:", len(top_tfidf_records))
print("Number of unique speeches:", len(speech_counts))
print("Speeches with exactly 10 records:", len(speech_counts) - len(incorrect_count_speeches))
print("Speeches with an incorrect record count:", len(incorrect_count_speeches))
print("Records with empty fields:", len(empty_field_records))


