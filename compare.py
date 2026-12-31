"""compare.py - compare two or more DNA sequences (requirement 11).

IMPORTANT: this is a SIMPLE comparison, NOT a full alignment.
  - percent_identity  lines the sequences up base 1 vs base 1, 2 vs 2, ...
                      with no gaps, so one inserted base shifts everything.
  - kmer_similarity   compares which short 4-letter "words" the sequences share,
                      ignoring where those words are.
A real alignment (Needleman-Wunsch, BLAST) inserts gaps to find the best match.
"""

from analysis import valid_only

# ---------------------------------------------------------------- constants
KMER_SIZE = 4                     # length of each "word" for k-mer similarity
MEASURES = ["kmer", "identity"]   # what the heatmap can show


def percent_identity(seq1, seq2):
    """Percent of positions that hold the same base, over the shorter length."""
    shorter = min(len(seq1), len(seq2))
    if shorter == 0:
        return 0.0
    matches = 0
    for i in range(shorter):                 # position-by-position, no gaps
        if seq1[i] == seq2[i]:
            matches += 1
    return round(matches / shorter * 100, 2)


def get_kmers(sequence, k=KMER_SIZE):
    """Return the SET of all k-letter words in the sequence (duplicates removed)."""
    kmers = set()
    for i in range(len(sequence) - k + 1):
        kmers.add(sequence[i:i + k])
    return kmers


def kmer_similarity(seq1, seq2, k=KMER_SIZE):
    """Shared k-mers divided by all unique k-mers of both sequences, as a percent."""
    kmers1 = get_kmers(seq1, k)
    kmers2 = get_kmers(seq2, k)
    all_kmers = kmers1 | kmers2              # union: every word seen in either
    if not all_kmers:
        return 0.0
    shared = kmers1 & kmers2                 # intersection: words seen in both
    return round(len(shared) / len(all_kmers) * 100, 2)


def compare_pair(result1, result2):
    """All comparison numbers for two analyzed (valid) sequences."""
    seq1 = result1["sequence"]
    seq2 = result2["sequence"]
    return {"sequence_1": result1["id"], "sequence_2": result2["id"],
            "identity_percent": percent_identity(seq1, seq2),
            "kmer_similarity_percent": kmer_similarity(seq1, seq2),
            "length_difference": abs(result1["length"] - result2["length"]),
            "gc_difference": round(abs(result1["gc_percent"] - result2["gc_percent"]), 2)}


def compare_all(results):
    """Compare every pair of VALID sequences. Returns a list of pair dicts.

    Raises ValueError if fewer than 2 valid sequences are available.
    """
    valid = valid_only(results)
    if len(valid) < 2:
        raise ValueError("Comparison needs at least 2 valid sequences.")
    pairs = []
    for i in range(len(valid)):
        for j in range(i + 1, len(valid)):   # j > i, so each pair appears once
            pairs.append(compare_pair(valid[i], valid[j]))
    return pairs


def score_pair(seq1, seq2, measure):
    """One score for the heatmap: 'kmer' similarity or position 'identity'."""
    if measure == "identity":
        return percent_identity(seq1, seq2)
    return kmer_similarity(seq1, seq2)


def similarity_matrix(results, measure="kmer"):
    """Square grid of scores (every valid sequence vs every other) for the heatmap.

    Returns (ids, matrix) where matrix[row][col] is a percent.
    """
    valid = valid_only(results)
    ids = [result["id"] for result in valid]
    matrix = []
    for row_result in valid:
        row = []
        for col_result in valid:
            row.append(score_pair(row_result["sequence"], col_result["sequence"], measure))
        matrix.append(row)
    return ids, matrix
