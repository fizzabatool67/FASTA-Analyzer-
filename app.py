"""app.py - the Streamlit user interface. DISPLAY ONLY.

Data flow:
  login (auth.py) or demo account -> upload / Load sample data -> read_fasta() -> analyze_all() -> st.session_state["results"]
  Every section below only READS those results and shows them.
  No biology is calculated in this file.

Run with:  streamlit run app.py
"""

from pathlib import Path

import pandas as pd
import streamlit as st

import charts
import theme
from analysis import (NUCLEOTIDES, READING_FRAMES, add_motif_hits, analyze_all,
                      clean_motif, summary_numbers, valid_only)
from compare import compare_all
from auth import DEMO_USER, check_login
from exporter import build_csv, build_text_report, build_zip, figure_to_png
from fasta_tools import read_fasta

# ---------------------------------------------------------------- constants
SAMPLE_PATH = Path(__file__).parent / "sample_data" / "sample.fasta"
ICON_PATH = Path(__file__).parent / "assets" / "icon.png"      # browser-tab icon
UPLOAD_TYPES = ["fasta", "fa", "fna", "ffn", "txt"]
SECTIONS = ["Overview", "Composition", "Sequence Tools", "Motif Search",
            "Comparison", "Report & Export"]
DEFAULT_MOTIF = "GAATTC"
QUICK_MOTIFS = {"GAATTC": "EcoRI site", "GGATCC": "BamHI site", "TATA": "TATA box", "ATG": "Start codon"}
HELIX_BASES = 44                  # base pairs shown in the helix window
MAX_CARDS = 12                    # more sequences than this -> the table only
MEASURE_LABELS = {"kmer": "4-mer similarity", "identity": "Percent identity"}
NOT_ALIGNMENT = ("Simple comparison, NOT a full alignment. Identity compares base 1 with "
                 "base 1, base 2 with base 2 ... (no gaps). 4-mer similarity compares which "
                 "4-letter words both sequences contain.")
# What session_state starts with. It survives every rerun (every click).
STATE_DEFAULTS = {"logged_in": False, "username": "", "login_error": "",
                  "results": None, "file_name": "", "error": "", "load_count": 0,
                  "theme": theme.DEFAULT_THEME, "motif_error": "",
                  "just_loaded": False, "downloaded": False}


# ---------------------------------------------------------------- session state
def init_state():
    """Create every session_state key once, the first time the page opens."""
    for key, value in STATE_DEFAULTS.items():
        if key not in st.session_state:
            st.session_state[key] = value
    if "png_cache" not in st.session_state:
        st.session_state["png_cache"] = {}            # chart PNGs, made once per theme


def set_theme(name):
    """Runs when a theme is clicked in the picker."""
    st.session_state["theme"] = name


def load_text(text, file_name):
    """Parse and analyze ONCE, then keep the results in session_state."""
    try:
        results = analyze_all(read_fasta(text))
        st.session_state["results"] = results
        st.session_state["error"] = st.session_state["motif_error"] = ""
        st.session_state["just_loaded"] = True
        st.session_state["downloaded"] = False
        st.session_state["png_cache"] = {}            # new file -> old charts are stale
        st.session_state["section"] = SECTIONS[0]     # always start on the Overview
        st.session_state["load_count"] += 1           # gives the uploader a fresh, empty key
    except ValueError as problem:
        st.session_state["results"] = None
        st.session_state["error"] = f"{file_name}: {problem}"
    st.session_state["file_name"] = file_name


def handle_upload(uploader_key):
    """Runs only when the user picks a file (not on every click)."""
    uploaded = st.session_state[uploader_key]
    if uploaded is not None:
        load_text(uploaded.getvalue().decode("utf-8", errors="replace"), uploaded.name)


def load_sample():
    """Runs when 'Load sample data' is clicked."""
    load_text(SAMPLE_PATH.read_text(encoding="utf-8"), SAMPLE_PATH.name)


def mark_downloaded():
    """Runs when a download button is clicked: show a confirmation message."""
    st.session_state["downloaded"] = True


# ---------------------------------------------------------------- login and logout
def attempt_login():
    """Runs when 'Log in' is clicked: check the typed username and password."""
    username = st.session_state["login_username"]
    ok, message = check_login(username, st.session_state["login_password"])
    if ok:
        st.session_state["logged_in"] = True
        st.session_state["username"] = username.strip().lower()
        st.session_state["login_error"] = ""
        st.session_state["login_password"] = ""          # do not keep the password around
    else:
        st.session_state["login_error"] = message


def open_demo():
    """Runs when 'Open demo account' is clicked: no typing, sample data already loaded."""
    st.session_state["logged_in"] = True
    st.session_state["username"] = DEMO_USER
    load_sample()


def logout():
    """Runs when 'Log out' is clicked: forget the user, file and results. Keep the theme."""
    chosen_theme = st.session_state["theme"]
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    init_state()                                         # start again from the defaults
    st.session_state["theme"] = chosen_theme


def render_login():
    """The login page: big DNA helix on the left, the form and the demo account on the right."""
    st.html(theme.login_stage_html())
    with st.container(key="login_card"):
        st.markdown("## Sign in")
        with st.form("login_form", border=False):
            st.text_input("Username", key="login_username", placeholder="student")
            st.text_input("Password", type="password", key="login_password")
            st.form_submit_button("Log in", type="primary", on_click=attempt_login, width="stretch")
        if st.session_state["login_error"]:
            st.error(st.session_state["login_error"])
        st.html('<div class="or"><span>or</span></div>')
        st.button("Open demo account", icon=":material/genetics:", on_click=open_demo, width="stretch")
        st.caption("No password needed. Opens with sample data already loaded.")
        render_theme_picker()


# ---------------------------------------------------------------- top of the page
def render_theme_picker():
    """A pop-up with one colour swatch button per theme."""
    current = st.session_state["theme"]
    st.html(theme.swatch_css(current))
    with st.container(key="theme_picker", width="content"):
        with st.popover(theme.THEMES[current]["label"], icon=":material/palette:"):
            names = list(theme.THEMES)
            for row in range(0, len(names), 2):          # light themes left, dark themes right
                for name, column in zip(names[row:row + 2], st.columns(2, gap="small")):
                    column.button(theme.THEMES[name]["label"], key=f"theme_{name}",
                                  on_click=set_theme, args=(name,), width="stretch")


def render_header():
    """Top bar: logo and title on the left, theme picker and user menu on the right."""
    with st.container(key="topbar", horizontal=True, vertical_alignment="center",
                      horizontal_alignment="distribute"):
        st.markdown(theme.brand_html(), unsafe_allow_html=True, width="content")
        with st.container(key="topbar_actions", horizontal=True, width="content"):
            render_theme_picker()
            with st.container(key="user_menu", width="content"):
                with st.popover(st.session_state["username"], icon=":material/account_circle:"):
                    st.caption(f"Signed in as {st.session_state['username']}")
                    st.button("Log out", icon=":material/logout:", on_click=logout, width="stretch")


def render_helix(results):
    """The DNA window. Once a file is loaded, the helix spells its first valid sequence."""
    valid = valid_only(results or [])
    if valid:
        shown = min(HELIX_BASES, valid[0]["length"])
        st.html(theme.helix_window_html(valid[0]["sequence"][:shown], valid[0]["complement"][:shown],
                                        f"{valid[0]['id']} · bases 1–{shown}"))
    else:
        st.html(theme.helix_window_html(*theme.DEFAULT_STRANDS, "Your sequence will appear here"))


def render_file_inputs():
    """The file uploader and the 'Load sample data' button."""
    key = f"uploader_{st.session_state['load_count']}"
    st.file_uploader("FASTA file (.fasta, .fa, .fna, .ffn, .txt)", type=UPLOAD_TYPES, key=key,
                     on_change=handle_upload, args=(key,))
    st.button("Load sample data", icon=":material/science:", on_click=load_sample)


def render_start():
    """Shown while no file is loaded: the input panel (and the error, if the last file failed)."""
    with st.container(key="start_card"):
        st.markdown("## Open a FASTA file")
        if st.session_state["error"]:
            st.error(st.session_state["error"])
        render_file_inputs()


def render_file_bar(results):
    """One line about the loaded file, a validation badge and a way to open another file."""
    invalid = summary_numbers(results)["invalid"]
    badge = (theme.status_html("ok", "All sequences valid") if invalid == 0
             else theme.status_html("warn", f"{invalid} invalid, excluded"))
    with st.container(key="file_bar", horizontal=True, vertical_alignment="center",
                      horizontal_alignment="distribute"):
        st.html(theme.file_line_html(st.session_state["file_name"], len(results), badge), width="content")
        with st.container(key=f"open_file_{st.session_state['load_count']}", width="content"):
            with st.popover("Open another file", icon=":material/upload_file:"):
                render_file_inputs()
    if st.session_state["just_loaded"]:
        st.toast(f"Analyzed {len(results)} sequence(s)", icon=":material/check_circle:")
        st.session_state["just_loaded"] = False


# ---------------------------------------------------------------- small display helpers
def show_table(table):
    """Show a table with numbers rounded to 2 decimals."""
    st.table(table.style.format(precision=2))


def show_sequence(label, text, kind="dna"):
    """A bold label plus the sequence in a scrollable box with coloured letters."""
    st.markdown(f"**{label}** · {len(text):,} letters")
    st.html(theme.sequence_box_html(text, kind))


def show_chart(figure, name):
    """A chart inside its own card."""
    with st.container(key=f"chart_{name}"):
        st.pyplot(figure)


def choose_sequence(results, key):
    """Drop-down of valid sequences. Returns the chosen result dict."""
    valid = valid_only(results)
    ids = [result["id"] for result in valid]
    picked_id = st.selectbox("Sequence", ids, key=key)
    position = ids.index(picked_id) if picked_id in ids else 0   # safe after a new file
    return valid[position]


def motif_cover(length, positions, motif_length):
    """One True/False per base: True if the base is part of any motif hit (hits may overlap)."""
    covered = [False] * length
    for start in positions:
        for index in range(start - 1, start - 1 + motif_length):
            covered[index] = True
    return covered


# ---------------------------------------------------------------- tables (formatting only)
def overview_table(results):
    """Overview table: id, description, length and validation result."""
    rows = []
    for result in results:
        rows.append({"ID": result["id"], "Description": result["description"],
                     "Length": result["length"],
                     "Valid": "Yes" if result["is_valid"] else "No",
                     "Invalid characters": ", ".join(result["bad_characters"])})
    return pd.DataFrame(rows).set_index("ID")


def composition_table(results):
    """Composition table: counts and percents of each base, plus GC and AT."""
    rows = []
    for result in valid_only(results):
        row = {"ID": result["id"], "Length": result["length"]}
        for base in NUCLEOTIDES:
            row[base] = result["counts"][base]
            row[base + " %"] = result["percents"][base]
        row["GC %"] = result["gc_percent"]
        row["AT %"] = result["at_percent"]
        rows.append(row)
    return pd.DataFrame(rows).set_index("ID")


def codon_table(result):
    """Codon table: start and stop codon positions for each reading frame."""
    rows = []
    for frame, found in result["codons"].items():
        rows.append({"Frame": f"Frame {frame}",
                     "Start (ATG) at": ", ".join(str(p) for p in found["start"]) or "none",
                     "Stop codons at": ", ".join(str(p) for p in found["stop"]) or "none"})
    return pd.DataFrame(rows).set_index("Frame")


def motif_table(results):
    """Motif table: number of hits and their positions per valid sequence."""
    rows = []
    for result in valid_only(results):
        rows.append({"ID": result["id"], "Hits": len(result["motif_hits"]),
                     "Positions (1-based)": ", ".join(str(p) for p in result["motif_hits"]) or "none"})
    return pd.DataFrame(rows).set_index("ID")


def pairs_table(pairs):
    """Comparison table with readable column names."""
    table = pd.DataFrame(pairs)
    table = table.rename(columns={"sequence_1": "Sequence 1", "sequence_2": "Sequence 2",
                                  "identity_percent": "Identity %",
                                  "kmer_similarity_percent": "4-mer similarity %",
                                  "length_difference": "Length difference",
                                  "gc_difference": "GC difference"})
    return table.set_index(["Sequence 1", "Sequence 2"])


# ---------------------------------------------------------------- the 6 sections
def render_overview(results, theme_name):
    """Section 1: summary numbers, one card per sequence, and the same facts as a table."""
    st.markdown("## Overview")
    summary = summary_numbers(results)
    st.html(theme.figures_html([("Sequences", f"{summary['sequences']:,}"),
                                ("Total bases (valid)", f"{summary['total_bases']:,}"),
                                ("Average length", f"{summary['average_length']:,}"),
                                ("Average GC", f"{summary['average_gc']}%")]))
    few = len(results) <= MAX_CARDS
    if few:
        st.html(theme.sequence_cards_html(results))
    with st.expander("Overview table", expanded=not few):
        show_table(overview_table(results))
    if summary["invalid"]:
        st.warning(f"Failed validation: {summary['invalid']} of {len(results)}. Invalid sequences are "
                   "listed here but excluded from all calculations.")
    else:
        st.success("All sequences passed validation (only A, T, G, C found).")


def render_composition(results, theme_name):
    """Section 2: composition table and all composition charts."""
    st.markdown("## Nucleotide composition")
    show_table(composition_table(results))
    show_chart(charts.composition_chart(results, theme_name), "composition")
    left, right = st.columns(2)
    with left:
        show_chart(charts.gc_comparison_chart(results, theme_name), "gc")
    with right:
        show_chart(charts.at_comparison_chart(results, theme_name), "at")
    show_chart(charts.length_distribution_chart(results, theme_name), "length")
    st.markdown("### GC sliding window")
    chosen = choose_sequence(results, "composition_pick")
    show_chart(charts.gc_window_chart(chosen, theme_name), "window")


def render_tools(results, theme_name):
    """Section 3: both strands, reverse complement, RNA, protein and codon track."""
    st.markdown("## Sequence tools")
    picker, frames = st.columns(2)
    with picker:
        chosen = choose_sequence(results, "tools_pick")
    frame = frames.radio("Reading frame for translation", READING_FRAMES, horizontal=True, key="frame")
    st.markdown(f"**Double strand** · original DNA (5'→3') on top, complement (3'→5') below · "
                f"{chosen['length']:,} base pairs")
    st.html(theme.duplex_html(chosen["sequence"], chosen["complement"]))
    if chosen["length"] > theme.MAX_DUPLEX:
        st.caption(f"The double-strand view shows the first {theme.MAX_DUPLEX:,} base pairs. "
                   "The boxes below show everything.")
    st.html(theme.legend_html([("fA", "A adenine"), ("fT", "T thymine (U in RNA)"),
                               ("fG", "G guanine"), ("fC", "C cytosine")]))
    show_sequence("Complement (3'→5')", chosen["complement"])
    show_sequence("Reverse complement (5'→3')", chosen["reverse_complement"])
    show_sequence("RNA (transcribed: T → U)", chosen["rna"], "rna")
    show_sequence(f"Protein (frame {frame}, green M = start, red * = stop)",
                  chosen["proteins"][frame], "protein")
    leftover = chosen["leftovers"][frame]
    if leftover:
        st.info(f"{leftover} leftover base(s) at the end could not form a full codon, so they were ignored.")
    show_chart(charts.codon_track_chart(chosen, theme_name), "codons")
    show_table(codon_table(chosen))


def run_motif_search(quick_motif=""):
    """Runs when Search or a quick motif is clicked. Saves the hits inside the results."""
    if quick_motif:
        st.session_state["motif_text"] = quick_motif
    motif, st.session_state["motif_error"] = clean_motif(st.session_state["motif_text"])
    if not st.session_state["motif_error"]:
        add_motif_hits(st.session_state["results"], motif)


def render_motif_form():
    """The motif text box (Enter also searches) and the quick motif buttons."""
    if "motif_text" not in st.session_state:     # Streamlit forgets a box that was not on screen
        st.session_state["motif_text"] = st.session_state["results"][0]["motif"] or DEFAULT_MOTIF
    with st.form("motif_form", border=False):
        box, button = st.columns([5, 1], vertical_alignment="bottom")
        box.text_input("Motif (A, T, G, C only)", key="motif_text")
        button.form_submit_button("Search", type="primary", icon=":material/search:",
                                  on_click=run_motif_search, width="stretch")
    with st.container(key="quick_motifs", horizontal=True):
        for motif, name in QUICK_MOTIFS.items():
            st.button(f"{motif} · {name}", key=f"quick_{motif}", on_click=run_motif_search, args=(motif,))


def render_motifs(results, theme_name):
    """Section 4: motif search with every hit highlighted."""
    st.markdown("## Motif search")
    st.caption("Case-insensitive. Overlapping matches are counted. Positions start at 1.")
    render_motif_form()
    if st.session_state["motif_error"]:
        st.error(st.session_state["motif_error"])
        return
    if not results[0]["motif"]:
        return
    show_table(motif_table(results))
    for result in valid_only(results):
        covered = motif_cover(result["length"], result["motif_hits"], len(result["motif"]))
        st.markdown(f"**{result['id']}** · {len(result['motif_hits'])} hit(s) for `{result['motif']}`")
        st.html(theme.sequence_box_html(result["sequence"], "dna", covered))


def render_comparison(results, theme_name):
    """Section 5: pairwise table and heatmap (needs 2 or more valid sequences)."""
    st.markdown("## Sequence comparison")
    st.info(NOT_ALIGNMENT)
    try:
        pairs = compare_all(results)
    except ValueError as problem:
        st.warning(f"{problem} Upload a file with more valid sequences.")
        return
    show_table(pairs_table(pairs))
    measure = st.radio("Heatmap shows", list(MEASURE_LABELS), horizontal=True,
                       format_func=MEASURE_LABELS.get, key="measure")
    show_chart(charts.similarity_heatmap(results, theme_name, measure), "heatmap")


def chart_pngs(results, theme_name):
    """All report charts as PNG bytes. Made once per theme, then reused."""
    cache = st.session_state["png_cache"]
    if theme_name not in cache:
        figures = charts.summary_charts(results, theme_name)
        cache[theme_name] = {name: figure_to_png(figure) for name, figure in figures.items()}
    return cache[theme_name]


def pairs_or_empty(results):
    """Comparison pairs for the report, or [] if there are not enough sequences."""
    try:
        return compare_all(results)
    except ValueError:
        return []


def render_downloads(report, csv_text, pngs):
    """CSV, TXT, ZIP and single-PNG download buttons."""
    stem = Path(st.session_state["file_name"]).stem or "fasta"
    columns = st.columns(3)
    columns[0].download_button("Download CSV", csv_text, f"{stem}_results.csv", "text/csv",
                               on_click=mark_downloaded, width="stretch", icon=":material/table_view:")
    columns[1].download_button("Download text report", report, f"{stem}_report.txt", "text/plain",
                               on_click=mark_downloaded, width="stretch", icon=":material/description:")
    columns[2].download_button("Download all (ZIP)", build_zip(report, csv_text, pngs),
                               f"{stem}_analysis.zip", "application/zip", type="primary",
                               on_click=mark_downloaded, width="stretch", icon=":material/folder_zip:")
    chosen = st.selectbox("Download a single chart (PNG)", list(pngs))
    st.download_button("Download chart", pngs[chosen], chosen, "image/png",
                       on_click=mark_downloaded, icon=":material/image:")


def render_report(results, theme_name):
    """Section 6: report preview and every download."""
    st.markdown("## Report and export")
    frame = st.radio("Translation frame used in the report", READING_FRAMES,
                     horizontal=True, key="report_frame")
    pngs = chart_pngs(results, theme_name)
    file_name = st.session_state["file_name"]
    report = build_text_report(file_name, results, pairs_or_empty(results), list(pngs), frame)
    csv_text = build_csv(file_name, results)
    render_downloads(report, csv_text, pngs)
    if st.session_state["downloaded"]:
        st.success("Report downloaded.")
    with st.expander("Report preview", expanded=True):
        st.code(report, language=None)


SECTION_SCREENS = {SECTIONS[0]: render_overview, SECTIONS[1]: render_composition,
                   SECTIONS[2]: render_tools, SECTIONS[3]: render_motifs,
                   SECTIONS[4]: render_comparison, SECTIONS[5]: render_report}


def render_section(section, results, theme_name):
    """Show the chosen section, or a friendly message if there is nothing to show."""
    with st.container(key=f"screen_{SECTIONS.index(section)}"):      # this key starts the fade-in
        if section != SECTIONS[0] and not valid_only(results):
            st.warning("None of the sequences is valid DNA, so there is nothing to show here. See Overview.")
            return
        SECTION_SCREENS[section](results, theme_name)


# ---------------------------------------------------------------- main
def main():
    """Build the page from top to bottom (Streamlit re-runs this on every click)."""
    st.set_page_config(page_title="FASTA Sequence Analyzer", page_icon=str(ICON_PATH), layout="wide")
    init_state()
    theme_name = st.session_state["theme"]
    st.html(theme.base_css())
    st.html(theme.theme_css(theme_name))
    if not st.session_state["logged_in"]:          # not logged in -> only the login page
        render_login()
        return
    results = st.session_state["results"]
    render_header()
    render_helix(results)
    if not results:                                # no file yet -> only the input panel
        render_start()
        return
    render_file_bar(results)
    section = st.radio("Analysis", SECTIONS, horizontal=True, key="section",
                       label_visibility="collapsed")
    render_section(section, results, theme_name)


main()
