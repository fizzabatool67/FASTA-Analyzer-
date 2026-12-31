"""charts.py - every chart as a matplotlib Figure (requirement 12).

Required charts: nucleotide composition, GC comparison, AT comparison,
sequence length distribution. Bonus: GC sliding window, codon track, heatmap.

We build Figure objects directly (not pyplot), so nothing is shared between
users and no figure has to be closed by hand. st.pyplot(figure) shows them.
"""

from pathlib import Path

from matplotlib import font_manager
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator

from analysis import NUCLEOTIDES, valid_only
from compare import similarity_matrix
from theme import BASE_HATCHES, chart_palette

# ---------------------------------------------------------------- constants
FIG_SIZE = (11, 4.6)
HALF_SIZE = (6.6, 4.4)                   # GC and AT charts sit side by side
FONT = "IBM Plex Sans"                   # same font as the page, shipped in the static/ folder
FONT_FOLDER = Path(__file__).parent / "static"
for font_file in FONT_FOLDER.glob("*.ttf"):
    font_manager.fontManager.addfont(font_file)
EDGE_WIDTH = 1.5                         # thin gap between bars, in the background colour


# ---------------------------------------------------------------- shared styling
def new_chart(theme_name, title, x_label, y_label, size=FIG_SIZE):
    """Make an empty, fully themed chart. Returns (figure, axes, colours)."""
    colors = chart_palette(theme_name)
    figure = Figure(figsize=size, facecolor=colors["bg"])
    axes = figure.subplots()
    axes.set_facecolor(colors["bg"])
    axes.set_title(title, color=colors["text"], fontfamily=FONT, fontweight="semibold",
                   fontsize=14, loc="left", pad=14)
    axes.set_xlabel(x_label, color=colors["muted"], fontfamily=FONT, fontsize=11)
    axes.set_ylabel(y_label, color=colors["muted"], fontfamily=FONT, fontsize=11)
    axes.tick_params(colors=colors["muted"], labelsize=10, length=0, labelfontfamily=FONT)
    axes.spines[["top", "right"]].set_visible(False)        # open, report-style frame
    axes.spines[["left", "bottom"]].set_color(colors["grid"])
    axes.grid(True, axis="y", color=colors["grid"], linewidth=0.8)
    axes.set_axisbelow(True)                       # grid behind the bars
    return figure, axes, colors


def add_legend(axes, colors, below=False):
    """A simple legend in the theme colours (below=True puts it under the chart)."""
    place = {"loc": "upper center", "bbox_to_anchor": (0.5, -0.3), "ncol": 2} if below else {}
    axes.legend(facecolor=colors["bg"], edgecolor=colors["grid"], labelcolor=colors["text"],
                frameon=True, prop={"family": FONT, "size": 9}, **place)


def sequence_ticks(axes, ids):
    """Put sequence names under the bars, slightly tilted so they do not overlap."""
    axes.set_xticks(range(len(ids)), ids, rotation=20, ha="right", fontfamily=FONT)


# ---------------------------------------------------------------- the 4 required charts
def composition_chart(results, theme_name):
    """Grouped bars: % of A, T, G, C for each valid sequence."""
    valid = valid_only(results)
    figure, axes, colors = new_chart(theme_name, "Nucleotide composition", "Sequence", "Percent of bases (%)")
    bar_width = 0.2
    for number, base in enumerate(NUCLEOTIDES):
        positions = [i + (number - 1.5) * bar_width for i in range(len(valid))]
        heights = [result["percents"][base] for result in valid]
        axes.bar(positions, heights, bar_width, label=base, color=colors["bases"][base],
                 hatch=BASE_HATCHES[base], hatchcolor=colors["bg"],
                 edgecolor=colors["bg"], linewidth=EDGE_WIDTH)
    sequence_ticks(axes, [result["id"] for result in valid])
    add_legend(axes, colors)
    return figure


def percent_bar_chart(results, theme_name, key, title, hatch):
    """One bar per sequence for a percent value (used for GC and AT)."""
    valid = valid_only(results)
    figure, axes, colors = new_chart(theme_name, title, "Sequence", "Percent (%)", HALF_SIZE)
    values = [result[key] for result in valid]
    bars = axes.bar(range(len(valid)), values, 0.45, color=colors["bar"], hatch=hatch,
                    hatchcolor=colors["bg"], edgecolor=colors["bar"], linewidth=EDGE_WIDTH,
                    label=title.split()[0] + " %")
    axes.bar_label(bars, fmt="%.1f", color=colors["text"], fontfamily=FONT, fontsize=10, padding=3,
                   bbox={"facecolor": colors["bg"], "edgecolor": "none", "pad": 1}, zorder=4)
    axes.axhline(50, color=colors["text"], linestyle="--", linewidth=1.2, label="50% line")
    axes.set_ylim(0, 105)
    sequence_ticks(axes, [result["id"] for result in valid])
    add_legend(axes, colors)
    return figure


def gc_comparison_chart(results, theme_name):
    """GC content of every valid sequence, side by side."""
    return percent_bar_chart(results, theme_name, "gc_percent", "GC content comparison", "")


def at_comparison_chart(results, theme_name):
    """AT content of every valid sequence, side by side (hatched to tell it apart)."""
    return percent_bar_chart(results, theme_name, "at_percent", "AT content comparison", "//")


def length_distribution_chart(results, theme_name):
    """Histogram: how many sequences fall in each length range."""
    lengths = [result["length"] for result in valid_only(results)]
    figure, axes, colors = new_chart(theme_name, "Sequence length distribution",
                                     "Length (bases)", "Number of sequences")
    axes.hist(lengths, bins=min(10, len(lengths)), color=colors["bar"],
              edgecolor=colors["bg"], linewidth=EDGE_WIDTH, rwidth=0.9, label="sequences")
    average = sum(lengths) / len(lengths)
    axes.axvline(average, color=colors["text"], linestyle="--", linewidth=1.2,
                 label=f"average = {average:.1f}")
    axes.yaxis.set_major_locator(MaxNLocator(integer=True))   # whole numbers only
    add_legend(axes, colors)
    return figure


# ---------------------------------------------------------------- bonus charts
def gc_window_chart(result, theme_name):
    """Line chart of GC% along one sequence (one point per window)."""
    positions = [point[0] for point in result["gc_window"]]
    values = [point[1] for point in result["gc_window"]]
    figure, axes, colors = new_chart(theme_name, f"GC sliding window - {result['id']}",
                                     "Window start position (base)", "GC (%)")
    axes.fill_between(positions, values, color=colors["bar"], alpha=0.15)
    axes.plot(positions, values, color=colors["bar"], linewidth=1.8, label="GC % per window")
    axes.axhline(result["gc_percent"], color=colors["text"], linestyle="--",
                 linewidth=1, label=f"whole sequence = {result['gc_percent']}%")
    axes.set_ylim(0, 105)
    add_legend(axes, colors)
    return figure


def codon_track_chart(result, theme_name):
    """One strip per reading frame: triangles = start ATG, squares = stop codons."""
    figure, axes, colors = new_chart(theme_name, f"Codon track - {result['id']}",
                                     "Position (base)", "", size=(11, 3.2))
    for frame, found in result["codons"].items():
        y = 4 - frame                                   # frame 1 drawn on top
        axes.barh(y, result["length"], left=1, height=0.5, color=colors["strip"])
        axes.scatter(found["start"], [y] * len(found["start"]), marker="^", s=70, zorder=3,
                     color=colors["start"], label="start (ATG)" if frame == 1 else None)
        axes.scatter(found["stop"], [y] * len(found["stop"]), marker="s", s=45, zorder=3,
                     color=colors["stop"], label="stop (TAA/TAG/TGA)" if frame == 1 else None)
    axes.set_yticks([3, 2, 1], ["Frame 1", "Frame 2", "Frame 3"])
    axes.set_xlim(0, result["length"] + 2)
    add_legend(axes, colors, below=True)
    return figure


def readable_ink(cell_color):
    """Black or white text, whichever is easier to read on this cell colour."""
    red, green, blue = cell_color[:3]
    brightness = 0.299 * red + 0.587 * green + 0.114 * blue
    return "#000000" if brightness > 0.55 else "#ffffff"


def annotate_heatmap(axes, matrix, image):
    """Write each score inside its square."""
    for row in range(len(matrix)):
        for col in range(len(matrix)):
            value = matrix[row][col]
            axes.text(col, row, f"{value:.0f}", ha="center", va="center",
                      color=readable_ink(image.to_rgba(value)), fontfamily=FONT, fontsize=11)


def similarity_heatmap(results, theme_name, measure="kmer"):
    """Grid of pairwise scores. measure = 'kmer' or 'identity'."""
    ids, matrix = similarity_matrix(results, measure)
    name = "4-mer similarity" if measure == "kmer" else "Percent identity"
    figure, axes, colors = new_chart(theme_name, f"{name} heatmap (%)", "", "", size=(7.5, 6))
    ramp = LinearSegmentedColormap.from_list("theme", [colors["strip"], colors["bar"]])
    image = axes.imshow(matrix, cmap=ramp, vmin=0, vmax=100)      # pale = 0, full accent = 100
    axes.set_xticks(range(len(ids)), ids, rotation=45, ha="right", fontfamily=FONT)
    axes.set_yticks(range(len(ids)), ids, fontfamily=FONT)
    axes.grid(False)
    annotate_heatmap(axes, matrix, image)
    axes.spines[:].set_visible(False)
    color_bar = figure.colorbar(image, ax=axes)
    color_bar.outline.set_visible(False)
    color_bar.ax.tick_params(colors=colors["muted"], length=0, labelfontfamily=FONT)
    return figure


# ---------------------------------------------------------------- for the ZIP / report
def safe_file_name(text):
    """Keep only letters, digits, '-' and '_' so an id like 'gi|12|x' is a safe file name."""
    safe = ""
    for character in text:
        safe += character if character.isalnum() or character in "-_" else "_"
    return safe


def summary_charts(results, theme_name):
    """The charts that go into the report ZIP. Returns {file_name: figure}."""
    charts = {"composition.png": composition_chart(results, theme_name),
              "gc_comparison.png": gc_comparison_chart(results, theme_name),
              "at_comparison.png": at_comparison_chart(results, theme_name),
              "length_distribution.png": length_distribution_chart(results, theme_name)}
    if len(valid_only(results)) >= 2:
        charts["similarity_heatmap.png"] = similarity_heatmap(results, theme_name)
    for result in valid_only(results):
        charts[f"gc_window_{safe_file_name(result['id'])}.png"] = gc_window_chart(result, theme_name)
        charts[f"codon_track_{safe_file_name(result['id'])}.png"] = codon_track_chart(result, theme_name)
    return charts
