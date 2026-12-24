
# Import tools and define the local transcript directory

from pathlib import Path
import re
import csv

transcripts_dir = Path(__file__).resolve().parent / "data" / "transcripts"


# Define the 20 dates included in the formal sample

target_dates = [
    "2016-11-09",
    "2016-11-07",
    "2016-11-02",
    "2016-11-01",
    "2016-10-31",
    "2016-10-29",
    "2016-10-28",
    "2016-10-27",
    "2016-10-26",
    "2016-10-23",
    "2016-10-22",
    "2016-10-21",
    "2016-10-20",
    "2016-10-18",
    "2016-10-17",
    "2016-10-15",
    "2016-10-13",
    "2016-10-12",
    "2016-10-11",
    "2016-10-05"
]


# Read transcript metadata and select the formal sample

files = sorted(transcripts_dir.glob("*.md"))

inventory = []
skipped_files = []

for file_path in files:
    content = file_path.read_text(encoding="utf-8")

    date_match = re.search(
        r"date:\s*['\"]?(\d{4}-\d{2}-\d{2})",
        content
    )
    description_match = re.search(
        r"description:\s*(.+)",
        content
    )
    source_match = re.search(
        r"source:\s*(\S+)",
        content
    )
    type_match = re.search(
        r"type:\s*(\w+)",
        content
    )

    if not date_match or not description_match or not source_match or not type_match:
        skipped_files.append(file_path.name)
        continue

    date = date_match.group(1)
    title = description_match.group(1).strip()
    source = source_match.group(1).strip()
    doc_type = type_match.group(1).lower()

    if (
        doc_type == "speech"
        and date in target_dates
    ):
        inventory.append({
            "date": date,
            "title": title,
            "source": source,
            "filename": file_path.name
        })

print("Skipped files:", len(skipped_files))

for filename in skipped_files:
    print(filename)


# Validate the selected speech inventory

print("Number of target dates:", len(target_dates))
print("Number of speeches selected:", len(inventory))

for speech in inventory:
    print(speech["date"], speech["filename"])

assert len(target_dates) == 20, "Expected exactly 20 target dates."
assert len(inventory) == 20, "Expected exactly 20 speeches."


# Export the formal speech inventory
project_dir = Path(__file__).resolve().parent

output_path = project_dir / "outputs" / "tables" / "speech_inventory.csv"
output_path.parent.mkdir(parents=True, exist_ok=True)

with output_path.open("w", newline="", encoding="utf-8") as csvfile:
    writer = csv.DictWriter(
        csvfile,
        fieldnames=["date", "title", "source", "filename"]
    )
    writer.writeheader()
    writer.writerows(inventory)

print("Speech inventory exported.")
print("Number of speeches:", len(inventory))
print("Output file:", output_path)