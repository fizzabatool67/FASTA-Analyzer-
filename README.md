# FASTA Sequence Analyzer

A Python application for DNA sequence processing, analysis and visualization,
built for the MPL class project ("Development of a Python-Based FASTA Sequence Analyzer").

It reads multi-sequence FASTA files, validates and analyzes each DNA sequence,
compares the sequences, draws charts and exports a full report (CSV, TXT, ZIP).

## How to run

Easiest (installs the libraries and starts the app):

```bash
python run.py
```

Or step by step:

```bash
pip install -r requirements.txt
streamlit run app.py
```

The app opens in your browser at http://localhost:8501.

**Quickest start:** click **Open demo account** on the login page. No typing: it signs in
as `demo` and opens the sample data straight away.

Or log in with a username and password:

| Username | Password |
|---|---|
| demo | dna2026 |
| student | mpl2026 |
| teacher | viva2026 |

Then click **Load sample data** to try it with `sample_data/sample.fasta`.
**Log out** (user menu, top right) clears the user and all loaded data, but keeps your theme.

Needs Python 3.10 or newer. The fonts (Bricolage Grotesque, IBM Plex Sans, IBM Plex Mono;
all under the SIL Open Font License) are in `static/`, so the design also works without internet.

## Folder structure

```
fasta_analyzer/
├── run.py              one-command launcher (install + start)
├── app.py              Streamlit user interface only (no biology)
├── auth.py             login check (passwords stored as SHA-256 hashes)
├── fasta_tools.py      read_fasta(), validate_sequence()
├── analysis.py         length, composition, GC/AT, complement, RNA, protein,
│                       codons, motifs, GC sliding window, analyze_all()
├── compare.py          percent identity, 4-mer similarity, pairwise table, heatmap grid
├── charts.py           7 matplotlib charts (4 required + 3 extra), coloured by the theme
├── exporter.py         CSV, text report, ZIP
├── theme.py            the 8 themes, DNA logo, 3D DNA helix, HTML pieces
├── assets/style.css    the look: layout, transitions, animations (colours come from theme.py)
├── assets/icon.png     browser-tab icon (DNA logo)
├── static/             font files
├── sample_data/sample.fasta   6 made-up demo sequences
├── .streamlit/config.toml     Streamlit base theme
├── VIVA_PACK.md        cheat sheet, viva questions, demo script
└── requirements.txt
```

## Sections (navigation bar)

| Section | What it shows |
|---|---|
| Overview | Summary numbers, one card per sequence with an animated A/T/G/C bar, overview table, validation warnings |
| Composition | Composition table, composition bar chart, GC and AT comparison, length distribution, GC sliding window |
| Sequence Tools | Double-strand view (every base above its partner), complement, reverse complement, RNA, protein (frame 1/2/3), codon track chart, codon table |
| Motif Search | Case-insensitive search, quick buttons (EcoRI, BamHI, TATA box, start codon), overlapping hits highlighted |
| Comparison | Percent identity, 4-mer similarity, length and GC difference, heatmap |
| Report & Export | Report preview, CSV / TXT / ZIP / PNG downloads |

## Themes

The theme picker (top right, and on the login page) has 8 themes. The charts use the same colours.

| Light | Dark |
|---|---|
| Light | Dark |
| Methylene Blue | GFP Glow |
| Safranin Rose | Crystal Violet |
| Nutrient Agar | Gel under UV |

The extra six are named after real lab dyes, a glowing protein, a growth medium and a gel under UV light.
To add a theme, copy one block in `THEMES` in `theme.py` and change its colours.

## DNA effects

- The helix under the top bar shows **your own DNA**: the first 44 base pairs of the first
  valid sequence, with the real bases written on the beads.
- It has 10.5 base pairs per turn, like real B-DNA.
- A light sweeps across it each time a file is opened.
- Changing the theme fades all colours, the section pill glides, and each section fades in.

## Design in one sentence

`app.py` calls `analyze_all()` **once** when a file is loaded and stores the results in
`st.session_state`. Every section only displays those stored results.

## Notes

- Comparison is a **simple comparison, NOT a full alignment** (no gaps are inserted).
- Invalid sequences (any letter other than A, T, G, C) are listed and flagged, but
  left out of every calculation.
- Nucleotide colours follow the usual sequencing convention (A green, C blue, G gold,
  T red). Each base also has its own hatch pattern, so the charts can be read in
  black-and-white print.
- The sample sequences are synthetic: they were made up for this demo.
- The login is a classroom demo: passwords are stored as SHA-256 hashes in `auth.py`,
  not in a database. A real product would use salted hashes, a database and HTTPS.
- The DNA helix is pure HTML + CSS (no JavaScript, no image files) and stops
  automatically if the computer is set to reduce motion.
- No Biopython, no regex, no classes: only plain functions, strings, lists and dicts.
