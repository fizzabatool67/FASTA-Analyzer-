"""fasta_tools.py - read FASTA text and validate DNA sequences.

Requirements covered:
  1  Read and parse FASTA files containing multiple DNA sequences.
  2  Extract sequence identifiers, descriptions and nucleotide sequences.
  3  Validate nucleotide sequences.
"""

# ---------------------------------------------------------------- constants
VALID_BASES = {"A", "T", "G", "C"}   # the only letters a valid DNA sequence may use
HEADER_SYMBOL = ">"                  # every FASTA record starts with this symbol


def parse_header(line):
    """Split a header line like '>seq1 my gene' into id and description."""
    header = line[1:].strip()            # drop the '>' and outer spaces
    parts = header.split(maxsplit=1)     # first word = id, rest = description
    seq_id = parts[0] if parts else "unnamed"
    description = parts[1] if len(parts) > 1 else ""
    return {"id": seq_id, "description": description, "sequence": ""}


def read_fasta(text):
    """Turn FASTA text into a list of dicts: {id, description, sequence}.

    Handles multi-line sequences, blank lines, spaces and lowercase letters.
    Raises ValueError with a friendly message if the text is not usable FASTA.
    """
    text = text.lstrip("﻿")                       # remove a hidden Windows marker
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if not lines:
        raise ValueError("The file is empty. Please upload a FASTA file.")
    if not lines[0].startswith(HEADER_SYMBOL):
        raise ValueError("This is not a FASTA file: the first line must start with '>'.")
    records = []
    for line in lines:
        if line.startswith(HEADER_SYMBOL):
            records.append(parse_header(line))         # a new record begins
        else:
            records[-1]["sequence"] += "".join(line.split()).upper()  # add bases, no spaces
    return records


def validate_sequence(sequence):
    """Check that a sequence only uses A, T, G and C.

    Returns (is_valid, bad_characters). bad_characters lists each wrong
    letter once, in the order it was first seen. An empty sequence is invalid.
    """
    bad_characters = []
    for base in sequence:
        if base not in VALID_BASES and base not in bad_characters:
            bad_characters.append(base)
    is_valid = len(sequence) > 0 and len(bad_characters) == 0
    return is_valid, bad_characters
