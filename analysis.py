"""analysis.py - every calculation done on a single sequence.

Requirements covered:
  4  Sequence length and nucleotide composition.
  5  GC and AT content.
  6  Complement and reverse complement.
  7  Transcription (DNA -> RNA).
  8  Translation (DNA -> protein).
  9  Start and stop codons.
  10 User-defined motif search.

Design: app.py calls analyze_all() ONCE after a file is loaded. It gets back a
list of result dictionaries and only DISPLAYS them. No biology lives in app.py.
"""

from fasta_tools import validate_sequence

# ---------------------------------------------------------------- constants
VALID_BASES = {"A", "T", "G", "C"}
NUCLEOTIDES = ["A", "T", "G", "C"]          # fixed order for tables and charts
COMPLEMENT_MAP = {"A": "T", "T": "A", "G": "C", "C": "G"}
START_CODON = "ATG"
STOP_CODONS = ["TAA", "TAG", "TGA"]
READING_FRAMES = [1, 2, 3]
DEFAULT_WINDOW = 20                         # bases per window in the GC sliding window

# The standard genetic code: all 64 DNA codons -> one-letter amino acid ("*" = stop)
CODON_TABLE = {
    "TTT": "F", "TTC": "F", "TTA": "L", "TTG": "L",
    "TCT": "S", "TCC": "S", "TCA": "S", "TCG": "S",
    "TAT": "Y", "TAC": "Y", "TAA": "*", "TAG": "*",
    "TGT": "C", "TGC": "C", "TGA": "*", "TGG": "W",
    "CTT": "L", "CTC": "L", "CTA": "L", "CTG": "L",
    "CCT": "P", "CCC": "P", "CCA": "P", "CCG": "P",
    "CAT": "H", "CAC": "H", "CAA": "Q", "CAG": "Q",
    "CGT": "R", "CGC": "R", "CGA": "R", "CGG": "R",
    "ATT": "I", "ATC": "I", "ATA": "I", "ATG": "M",
    "ACT": "T", "ACC": "T", "ACA": "T", "ACG": "T",
    "AAT": "N", "AAC": "N", "AAA": "K", "AAG": "K",
    "AGT": "S", "AGC": "S", "AGA": "R", "AGG": "R",
    "GTT": "V", "GTC": "V", "GTA": "V", "GTG": "V",
    "GCT": "A", "GCC": "A", "GCA": "A", "GCG": "A",
    "GAT": "D", "GAC": "D", "GAA": "E", "GAG": "E",
    "GGT": "G", "GGC": "G", "GGA": "G", "GGG": "G",
}


# ---------------------------------------------------------------- basic numbers
def sequence_length(sequence):
    """Return how many bases the sequence has."""
    return len(sequence)


def composition(sequence):
    """Count A, T, G, C and turn each count into a percentage.

    Returns (counts, percents), two dicts keyed by base letter.
    """
    counts = {base: 0 for base in NUCLEOTIDES}
    for base in sequence:
        if base in counts:
            counts[base] += 1
    total = len(sequence)
    percents = {}
    for base in NUCLEOTIDES:
        percents[base] = round(counts[base] / total * 100, 2) if total else 0.0
    return counts, percents


def gc_at_content(sequence):
    """Return (gc_percent, at_percent), each rounded to 2 decimals."""
    total = len(sequence)
    if total == 0:
        return 0.0, 0.0
    gc_count = sequence.count("G") + sequence.count("C")
    at_count = sequence.count("A") + sequence.count("T")
    gc_percent = round(gc_count / total * 100, 2)
    at_percent = round(at_count / total * 100, 2)
    return gc_percent, at_percent


# ---------------------------------------------------------------- transformations
def complement(sequence):
    """Swap every base for its partner: A<->T and G<->C."""
    result = ""
    for base in sequence:
        result += COMPLEMENT_MAP[base]
    return result


def reverse_complement(sequence):
    """Complement the sequence, then read it backwards (the other DNA strand)."""
    return complement(sequence)[::-1]


def transcribe(sequence):
    """DNA -> RNA: every T (thymine) becomes U (uracil)."""
    return sequence.replace("T", "U")


def translate(sequence, frame=1):
    """DNA -> protein in reading frame 1, 2 or 3. Stop codons become '*'.

    Returns (protein, leftover). leftover = bases at the end that could not
    form a full codon; they are ignored and the UI tells the user.
    """
    if frame not in READING_FRAMES:
        raise ValueError("Reading frame must be 1, 2 or 3.")
    start = frame - 1                                # frame 1 starts at index 0
    protein = ""
    for i in range(start, len(sequence) - 2, 3):     # jump 3 bases at a time
        protein += CODON_TABLE[sequence[i:i + 3]]
    leftover = max(len(sequence) - start, 0) % 3
    return protein, leftover


def find_codons(sequence):
    """Find ATG (start) and TAA/TAG/TGA (stop) in all three forward frames.

    Returns {1: {"start": [...], "stop": [...]}, 2: {...}, 3: {...}}
    using 1-based positions of the codon's first base.
    """
    codons = {}
    for frame in READING_FRAMES:
        codons[frame] = {"start": [], "stop": []}
        for i in range(frame - 1, len(sequence) - 2, 3):
            codon = sequence[i:i + 3]
            if codon == START_CODON:
                codons[frame]["start"].append(i + 1)
            elif codon in STOP_CODONS:
                codons[frame]["stop"].append(i + 1)
    return codons


# ---------------------------------------------------------------- motif search
def clean_motif(motif):
    """Remove spaces, uppercase the motif and check it.

    Returns (clean, error_message). error_message is "" when the motif is fine.
    """
    clean = "".join(motif.split()).upper()
    if clean == "":
        return clean, "Please type a motif first (for example GAATTC)."
    is_valid, bad_characters = validate_sequence(clean)
    if not is_valid:
        return clean, "A motif may only use A, T, G, C. Not allowed: " + ", ".join(bad_characters)
    return clean, ""


def find_motif(sequence, motif):
    """Return 1-based start positions of EVERY match, overlapping ones included.

    We slide one base at a time (not one motif length), so 'AAA' inside
    'AAAA' is found at positions 1 and 2.
    """
    motif, error = clean_motif(motif)
    if error:
        raise ValueError(error)
    sequence = sequence.upper()                      # case-insensitive search
    positions = []
    for i in range(len(sequence) - len(motif) + 1):
        if sequence[i:i + len(motif)] == motif:
            positions.append(i + 1)
    return positions


def add_motif_hits(results, motif):
    """Search one motif in every valid result and save the hits inside it.

    Raises ValueError with a friendly message if the motif is not valid.
    """
    clean, error = clean_motif(motif)
    if error:
        raise ValueError(error)
    for result in results:
        result["motif"] = clean
        if result["is_valid"]:
            result["motif_hits"] = find_motif(result["sequence"], clean)
    return results


# ---------------------------------------------------------------- bonus: GC window
def gc_sliding_window(sequence, window=DEFAULT_WINDOW):
    """GC% of each block of `window` bases, sliding one base at a time.

    Returns a list of (start_position, gc_percent) pairs for a line chart.
    If the sequence is shorter than the window, the whole sequence is one window.
    """
    window = min(window, len(sequence))
    points = []
    for i in range(len(sequence) - window + 1):
        gc_percent, _ = gc_at_content(sequence[i:i + window])
        points.append((i + 1, gc_percent))
    return points


# ---------------------------------------------------------------- run everything
def sequence_stats(sequence):
    """Every calculation for ONE valid sequence, collected in one dict."""
    counts, percents = composition(sequence)
    gc_percent, at_percent = gc_at_content(sequence)
    stats = {"counts": counts, "percents": percents,
             "gc_percent": gc_percent, "at_percent": at_percent,
             "complement": complement(sequence),
             "reverse_complement": reverse_complement(sequence),
             "rna": transcribe(sequence), "codons": find_codons(sequence),
             "gc_window": gc_sliding_window(sequence),
             "proteins": {}, "leftovers": {}}
    for frame in READING_FRAMES:                     # all 3 frames, so the UI just picks one
        stats["proteins"][frame], stats["leftovers"][frame] = translate(sequence, frame)
    return stats


def analyze_one(record):
    """Validate one FASTA record; if valid, add all its calculations."""
    sequence = record["sequence"]
    is_valid, bad_characters = validate_sequence(sequence)
    result = {"id": record["id"], "description": record["description"],
              "sequence": sequence, "length": sequence_length(sequence),
              "is_valid": is_valid, "bad_characters": bad_characters,
              "motif": "", "motif_hits": []}
    if is_valid:                                     # invalid sequences skip the maths
        result.update(sequence_stats(sequence))
    return result


def analyze_all(records):
    """Analyze every record ONCE. Returns a list of result dictionaries."""
    results = []
    for record in records:
        results.append(analyze_one(record))
    return results


def valid_only(results):
    """Keep only the results whose sequence passed validation."""
    return [result for result in results if result["is_valid"]]


def summary_numbers(results):
    """Numbers for the Overview summary cards (valid sequences only for bases/averages)."""
    valid = valid_only(results)
    total_bases = sum(result["length"] for result in valid)
    summary = {"sequences": len(results), "valid": len(valid),
               "invalid": len(results) - len(valid), "total_bases": total_bases,
               "average_length": 0.0, "average_gc": 0.0}
    if valid:
        summary["average_length"] = round(total_bases / len(valid), 2)
        gc_total = sum(result["gc_percent"] for result in valid)
        summary["average_gc"] = round(gc_total / len(valid), 2)
    return summary
