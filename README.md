# Constructing Political Identity in Donald Trump’s Campaign Speeches: A Computational Text Analysis

## Research question

How does Donald Trump construct “the American people” as a collective political identity through language?

This project applies basic computational text-analysis methods to a selected sample of 20 Donald Trump campaign speeches dated 5 October–9 November 2016. It was designed as a small-scale example of how Python can complement qualitative research in Cultural Studies and discourse analysis.

## Data and sample

The sample contains 20 speech transcripts. Their dates, titles, source URLs, and expected filenames are listed in [`outputs/tables/speech_inventory.csv`](outputs/tables/speech_inventory.csv).

The transcripts were obtained from the public GitHub dataset [`alexmill/trump_transcripts`](https://github.com/alexmill/trump_transcripts). The README in that repository describes a collection of 74 speech and debate documents and attributes the transcripts to [The American Presidency Project](https://www.presidency.ucsb.edu/).

**The original transcript files are not included in this repository.** The source GitHub repository did not display a reuse licence or contain a `LICENSE` file when checked on 30 October 2026. Public availability alone does not establish permission to redistribute the full transcript texts. To avoid republishing source material without confirmed permission, this project includes the inventory and analytical outputs, but not the transcripts or the KWIC excerpts.

For local reproduction, obtain the source dataset from [`alexmill/trump_transcripts`](https://github.com/alexmill/trump_transcripts), then place only the 20 Markdown files listed in `speech_inventory.csv` into `data/transcripts/`. Keep those source files local; they are excluded by `.gitignore`. Check the relevant source terms and permissions for your own use.

## Research workflow

The project follows this workflow:

1. **Research question:** examine how campaign language constructs a collective political identity.
2. **Data required:** a consistent set of campaign-speech transcripts, with dates and source information.
3. **Data source and selection:** use the transcript collection attributed to The American Presidency Project and select 20 speech documents.
4. **Processing:** extract speech bodies from Markdown files, lowercase the text, and tokenize English words using a regular expression.
5. **Analysis:** calculate per-speech word frequencies and normalized frequencies per 1,000 words; calculate TF-IDF weights across the 20 documents; extract KWIC contexts for selected terms.
6. **Interpretation:** compare recurring lexical patterns and inspect their surrounding contexts to develop preliminary observations relevant to the research question.
7. **Limits:** these methods identify patterns in the selected texts; they do not establish audience reception, voter attitudes, or causal effects.

## Methods

- **Word frequency:** counts each token in each speech and calculates its normalized frequency per 1,000 words.
- **TF-IDF:** uses scikit-learn’s `TfidfVectorizer` to calculate term weights across the 20 speech documents. The English stop-word list is used, while selected personal pronouns (including *we*, *our*, *they*, and *them*) are retained for analysis.
- **KWIC (keyword in context):** extracts occurrences of *people*, *we*, *our*, *they*, *them*, and *American*, with a context window of up to 200 characters on each side. The KWIC CSV is generated locally and is not included in this repository because it contains excerpts from the source transcripts.

## Repository contents

- `export_speech_inventory.py` — selects the 20 speeches from the locally supplied transcript files and exports the inventory.
- `analyze_speeches.py` — extracts speech bodies and exports word-frequency data.
- `analyze_tfidf.py` — calculates TF-IDF, exports the top 10 terms for each speech, and generates a local KWIC file.
- `outputs/tables/speech_inventory.csv` — formal sample inventory and source URLs.
- `outputs/tables/word_frequency_by_speech.csv` — per-speech word counts and normalized frequencies.
- `outputs/tables/tfidf_by_speech.csv` — non-zero TF-IDF weights by speech.
- `outputs/tables/top_10_tfidf_terms_by_speech.csv` — the 10 highest-weighted TF-IDF terms for each speech.
- `data/transcripts/README.md` — instructions for supplying local source files.

## Reproducing the analysis

Python 3.10 or later is recommended.

1. Download the source dataset from [`alexmill/trump_transcripts`](https://github.com/alexmill/trump_transcripts).
2. Copy the 20 Markdown files named in `outputs/tables/speech_inventory.csv` from its `transcripts/` folder into this project's `data/transcripts/` folder. Do not commit those original transcript files to this repository.
3. Install the required package and run the scripts from the project root:

```bash
python -m pip install -r requirements.txt
python export_speech_inventory.py
python analyze_speeches.py
python analyze_tfidf.py
```

The scripts write the generated tables to `outputs/tables/`. `analyze_tfidf.py` also creates `multi_keyword_kwic.csv` locally. That file is excluded from the repository because it contains transcript excerpts.

## Output checks

The supplied formal outputs were checked and contain:

- 20 unique speeches in the inventory.
- 16,617 word-frequency rows covering all 20 speeches.
- 13,982 non-zero TF-IDF rows covering all 20 speeches.
- 200 top-term rows: exactly 10 terms for each of the 20 speeches.
- The local KWIC extraction generated 3,694 occurrences across the six target terms when run on the formal sample. These records have not been manually annotated as a complete dataset.

## Preliminary observations

The computational outputs and selected KWIC contexts suggest four recurring patterns for further qualitative interpretation:

1. **Collective belonging:** first-person plural forms such as we and our are used to establish a sense of shared identity and belonging. However, the groups they refer to vary across contexts, suggesting that the boundaries of this imagined collective are not fixed and do not necessarily encompass all Americans.
2. **The people as a political subject:** references to *the people* appear in contexts concerning government, political control, accountability, and legitimacy.
3. **Shared economic interests:** references to jobs, trade, manufacturing, and national prosperity connect economic concerns with the wider national community.
4. **Political boundaries:** references to the political establishment, special interests, and political elites frame political conflict as a tension between ordinary people and established political power.

These are **preliminary interpretations**, not the results of complete manual annotation or a systematic analysis of pronoun reference. Computational outputs help identify patterns and locate passages for qualitative close reading; they do not independently determine political meaning.

## Limitations

The sample contains 20 speeches from a limited period and is not intended to represent all of Trump’s campaign communication. Word frequency and TF-IDF identify recurring or document-discriminating terms, but do not by themselves establish how a collective identity is constructed. KWIC passages require interpretation in their local discourse context. The project does not measure audience reception, voter attitudes, or causal effects.

## Acknowledgements and source attribution

The transcript dataset used for this project was obtained from [`alexmill/trump_transcripts`](https://github.com/alexmill/trump_transcripts). Its README attributes the underlying transcripts to [The American Presidency Project](https://www.presidency.ucsb.edu/). Individual source-page URLs are preserved in `outputs/tables/speech_inventory.csv`.

The source transcripts are not redistributed here. Please consult the original dataset and source-site terms before reusing or redistributing transcript text.
