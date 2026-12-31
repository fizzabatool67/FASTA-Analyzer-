"""exporter.py - build the CSV, the text report and the ZIP (requirement 13).

Everything returns text or bytes, so Streamlit's download buttons can use it
directly. Nothing is written to disk.
"""

import io
import zipfile

import pandas as pd

from analysis import NUCLEOTIDES

# ---------------------------------------------------------------- constants
LINE_WIDTH = 60                    # bases per line when printing long sequences
DIVIDER = "=" * 64
SUB_DIVIDER = "-" * 64
NOTE_NOT_ALIGNMENT = "Note: simple comparison, NOT a full alignment."


# ---------------------------------------------------------------- small helpers
def wrap_sequence(sequence, width=LINE_WIDTH):
    """Split a long sequence into indented lines of `width` letters."""
    if sequence == "":
        return "    (empty)"
    lines = []
    for i in range(0, len(sequence), width):
        lines.append("    " + sequence[i:i + width])
    return "\n".join(lines)


def section(title, body_lines):
    """Join a section title and its lines into one block of text."""
    return "\n".join([DIVIDER, title, DIVIDER] + body_lines + [""])


def hits_text(positions):
    """Turn [3, 17] into '3; 17' (semicolons keep CSV columns safe)."""
    return "; ".join(str(position) for position in positions)


def figure_to_png(figure):
    """Save a matplotlib figure into PNG bytes (kept in memory, not on disk)."""
    buffer = io.BytesIO()
    figure.savefig(buffer, format="png", dpi=150, bbox_inches="tight",
                   facecolor=figure.get_facecolor())
    return buffer.getvalue()


# ---------------------------------------------------------------- CSV
def csv_row(file_name, result):
    """One CSV row (a dict) for one sequence. Invalid sequences get blank numbers."""
    counts = result.get("counts", {})
    percents = result.get("percents", {})
    row = {"file": file_name, "id": result["id"], "description": result["description"],
           "length": result["length"]}
    for base in NUCLEOTIDES:
        row[base + "_count"] = counts.get(base, "")
        row[base + "_percent"] = percents.get(base, "")
    row["GC_percent"] = result.get("gc_percent", "")
    row["AT_percent"] = result.get("at_percent", "")
    row["motif"] = result["motif"]
    row["motif_hit_count"] = len(result["motif_hits"]) if result["motif"] else ""
    row["motif_hits"] = hits_text(result["motif_hits"])
    row["valid"] = "yes" if result["is_valid"] else "no"
    return row


def build_csv(file_name, results):
    """Build the CSV text: one row per sequence."""
    rows = [csv_row(file_name, result) for result in results]
    table = pd.DataFrame(rows)
    return table.to_csv(index=False)


# ---------------------------------------------------------------- text report sections
def report_overview(file_name, results):
    """File name, number of sequences and the identifiers."""
    valid_count = sum(1 for result in results if result["is_valid"])
    lines = [f"FASTA file name     : {file_name}",
             f"Number of sequences : {len(results)} "
             f"({valid_count} valid, {len(results) - valid_count} invalid)",
             "", "Sequence identifiers:"]
    for number, result in enumerate(results, start=1):
        lines.append(f"  {number}. {result['id']}  {result['description']}")
    return section("1. OVERVIEW", lines)


def report_lengths_gc(results):
    """Length, GC% and AT% of each sequence in a small text table."""
    lines = [f"{'ID':<22}{'Length':>8}{'GC %':>10}{'AT %':>10}  Status"]
    for result in results:
        if result["is_valid"]:
            lines.append(f"{result['id']:<22}{result['length']:>8}"
                         f"{result['gc_percent']:>10.2f}{result['at_percent']:>10.2f}  valid")
        else:
            bad = ", ".join(result["bad_characters"]) or "empty sequence"
            lines.append(f"{result['id']:<22}{result['length']:>8}{'-':>10}{'-':>10}"
                         f"  INVALID (bad: {bad}) - excluded")
    return section("2. LENGTH, GC AND AT CONTENT", lines)


def report_composition(results):
    """Count and percent of A, T, G, C for every valid sequence."""
    lines = []
    for result in results:
        if not result["is_valid"]:
            continue
        parts = []
        for base in NUCLEOTIDES:
            parts.append(f"{base}={result['counts'][base]} ({result['percents'][base]:.2f}%)")
        lines.append(f"{result['id']:<22}" + "  ".join(parts))
    return section("3. NUCLEOTIDE COMPOSITION", lines or ["No valid sequences."])


def report_motifs(results):
    """Motif search results: how many hits and where (1-based positions)."""
    motif = results[0]["motif"] if results else ""
    if motif == "":
        return section("4. MOTIF ANALYSIS", ["No motif was searched."])
    lines = [f"Motif: {motif}  (overlapping matches included, 1-based positions)"]
    for result in results:
        if result["is_valid"]:
            positions = hits_text(result["motif_hits"]) or "none"
            lines.append(f"{result['id']:<22}hits={len(result['motif_hits']):<4}at: {positions}")
    return section("4. MOTIF ANALYSIS", lines)


def report_sequences(results, frame):
    """Transcribed (RNA) and translated (protein) sequence of each valid record."""
    lines = []
    for result in results:
        if not result["is_valid"]:
            continue
        leftover = result["leftovers"][frame]
        lines += [SUB_DIVIDER, f">{result['id']}", "  RNA (transcribed):",
                  wrap_sequence(result["rna"]),
                  f"  Protein (translated, frame {frame}, '*' = stop):",
                  wrap_sequence(result["proteins"][frame]),
                  f"  Leftover bases ignored: {leftover}"]
    return section("5. TRANSCRIBED AND TRANSLATED SEQUENCES", lines or ["No valid sequences."])


def report_codons(results):
    """Start and stop codon positions per reading frame."""
    lines = []
    for result in results:
        if not result["is_valid"]:
            continue
        lines.append(f">{result['id']}")
        for frame, found in result["codons"].items():
            starts = hits_text(found["start"]) or "none"
            stops = hits_text(found["stop"]) or "none"
            lines.append(f"  frame {frame}: start ATG at {starts} | stop at {stops}")
    return section("6. START AND STOP CODONS", lines or ["No valid sequences."])


def report_comparison(pairs):
    """Pairwise comparison table, or a note if there was nothing to compare."""
    if not pairs:
        return section("7. SEQUENCE COMPARISON", ["Fewer than 2 valid sequences."])
    lines = [NOTE_NOT_ALIGNMENT,
             f"{'Pair':<36}{'Ident %':>9}{'4-mer %':>9}{'Len diff':>10}{'GC diff':>9}"]
    for pair in pairs:
        name = f"{pair['sequence_1']} vs {pair['sequence_2']}"
        lines.append(f"{name:<36}{pair['identity_percent']:>9.2f}"
                     f"{pair['kmer_similarity_percent']:>9.2f}"
                     f"{pair['length_difference']:>10}{pair['gc_difference']:>9.2f}")
    return section("7. SEQUENCE COMPARISON", lines)


def report_charts(chart_names):
    """List the summary visualization files that come with the report."""
    if not chart_names:
        return section("8. SUMMARY VISUALIZATIONS", ["No charts were generated."])
    lines = ["Saved as PNG files (inside the ZIP download):"]
    for name in chart_names:
        lines.append(f"  - {name}")
    return section("8. SUMMARY VISUALIZATIONS", lines)


# ---------------------------------------------------------------- full outputs
def build_text_report(file_name, results, pairs, chart_names, frame=1):
    """Put every report section together into one plain-text report."""
    title = ["FASTA SEQUENCE ANALYZER - ANALYSIS REPORT", ""]
    parts = [report_overview(file_name, results), report_lengths_gc(results),
             report_composition(results), report_motifs(results),
             report_sequences(results, frame), report_codons(results),
             report_comparison(pairs), report_charts(chart_names)]
    return "\n".join(title + parts)


def build_zip(report_text, csv_text, chart_pngs):
    """Pack report.txt, results.csv and every chart PNG into one ZIP (bytes).

    chart_pngs is a dict like {"composition.png": b"...png bytes..."}.
    """
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("report.txt", report_text)
        archive.writestr("results.csv", csv_text)
        for file_name, png_bytes in chart_pngs.items():
            archive.writestr("charts/" + file_name, png_bytes)
    return buffer.getvalue()
