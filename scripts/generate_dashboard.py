"""
generate_dashboard.py
=====================
Generates a Casablanca wholesale market price dashboard (PNG)
replicating the official "Prix de Gros" visual style.

Data source: Marché de Gros des Fruits et Légumes de Casablanca
Date: 04/02/2026
"""

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch
import numpy as np
from datetime import date

# ═══════════════════════════════════════════════════════════════════════════════
# DATA (extracted from the 02/04/2026 market image)
# ═══════════════════════════════════════════════════════════════════════════════

REPORT_DATE = "04/02/2026"
MARKET = "Marché de Gros des Fruits et Légumes de Casablanca"

LEGUMES = [
    # (name_fr, name_ar, min_price, max_price, top_price)
    ("TOMATES",      "طماطم",             2.00, 4.50,  7.00),
    ("COURGE",       "قرع",              2.50, 5.00,  None),
    ("CAROTTES",     "جزر",              2.50, 5.00,  None),
    ("OIGNONS FRAIS","بصل طري",          2.00, 4.50,  None),
    ("POMMES DE TERRE","بطاطس",          2.00, 3.80,  None),
    ("CHOUX FLEUR",  "قرنبيط",           1.00, 2.00,  None),
    ("CHOUX BLANC",  "كرنب أبيض",        1.20, 2.00,  None),
    ("COURGETTES",   "قرعة خضراء صغيرة",  4.00, 8.00,  None),
    ("CONCOMBRE",    "خيار",             3.00, 5.50,  None),
    ("AUBERGINES",   "باذنجان",           2.50, 5.50,  None),
]

FRUITS = [
    ("AVOCAT",       "أفوكادو",          15.00, 26.00, None),
    ("BANANES IMP.", "موز مستورد",       10.00, 15.00, None),
    ("BANANES LOC.", "موز محلي",          7.00, 10.50, None),
    ("ORANGES",      "برتقال",            3.00,  4.50, None),
    ("CLÉMENTINE",   "كليمنتين",          2.00,  5.50, None),
    ("KIWI IMP.",    "كيوي مستورد",      10.00, 18.00, None),
    ("FRAISE",       "فراولة",           12.00, 19.00, None),
    ("POMMES LOC.",  "تفاح محلي",         7.00, 13.00, None),
    ("POMMES IMP.",  "تفاح مستورد",      12.00, 23.00, None),
]

VIANDES = [
    ("BOVIN / لحم بقري", 72, 95),
    ("OVIN  / لحم غنمي", 105, 115),
]

# ═══════════════════════════════════════════════════════════════════════════════
# COLOUR PALETTE (matching the official sheet)
# ═══════════════════════════════════════════════════════════════════════════════
GREEN_DARK   = "#2E8B57"
GREEN_LIGHT  = "#7CCD7C"
YELLOW       = "#FFD700"
ORANGE       = "#FF8C00"
RED_LIGHT    = "#FF6347"
RED_DARK     = "#DC143C"
BG_CREAM     = "#FFFDF5"
HEADER_GREEN = "#1B7340"
HEADER_GOLD  = "#D4A017"
MEAT_BG      = "#F5E6CC"
GREY_TEXT    = "#555555"
WHITE        = "#FFFFFF"

def _bar_color(ratio):
    """Return a gradient color from green→yellow→orange→red based on price ratio."""
    if ratio < 0.25:
        return GREEN_DARK
    elif ratio < 0.45:
        return GREEN_LIGHT
    elif ratio < 0.60:
        return YELLOW
    elif ratio < 0.75:
        return ORANGE
    elif ratio < 0.90:
        return RED_LIGHT
    return RED_DARK


def _draw_section(ax, items, max_x, section_title_fr, section_title_ar, title_color):
    """Draw one horizontal bar chart section (Légumes or Fruits)."""
    n = len(items)
    y_pos = np.arange(n)

    for i, (name_fr, name_ar, pmin, pmax, ptop) in enumerate(items):
        y = n - 1 - i  # invert so first item is at top

        # Max price bar (full width) — gradient colour
        ratio = pmax / max_x
        bar_color = _bar_color(ratio)
        ax.barh(y, pmax, height=0.55, color=bar_color, alpha=0.85,
                edgecolor="white", linewidth=0.5, zorder=2)

        # Min price bar (lighter overlay from the right end)
        ax.barh(y, pmin, height=0.55, color=GREEN_DARK, alpha=0.45,
                edgecolor="none", zorder=3)

        # Price labels on the bars
        ax.text(pmax + 0.15, y + 0.08, f"{pmax:.2f}",
                fontsize=7, fontweight="bold", color=bar_color, va="center", zorder=5)
        if pmin > 0:
            ax.text(pmin - 0.15, y + 0.08, f"{pmin:.2f}",
                    fontsize=6.5, fontweight="bold", color=WHITE, va="center",
                    ha="right", zorder=5)

        # Top price marker (only Tomates has this)
        if ptop is not None:
            ax.plot(ptop, y, marker="o", color=RED_DARK, markersize=6, zorder=6)
            ax.text(ptop + 0.2, y + 0.08, f"{ptop:.2f}",
                    fontsize=6.5, fontweight="bold", color=RED_DARK, va="center", zorder=6)

        # Commodity labels (right side — Arabic, left side — French)
        ax.text(max_x + 0.6, y, name_ar, fontsize=7, va="center", ha="left",
                color=GREY_TEXT, style="normal")
        ax.text(max_x + 0.6, y - 0.25, name_fr, fontsize=5.5, va="center", ha="left",
                color="#888888", style="italic")

    # Section title
    ax.text(max_x + 0.6, n - 0.1, section_title_fr,
            fontsize=11, fontweight="bold", color=title_color, va="bottom", ha="left")
    ax.text(max_x + 3.5, n - 0.1, section_title_ar,
            fontsize=12, fontweight="bold", color=title_color, va="bottom", ha="left")

    # Formatting
    ax.set_xlim(0, max_x)
    ax.set_ylim(-0.6, n + 0.3)
    ax.set_yticks([])
    ax.invert_xaxis()
    ax.tick_params(axis="x", labelsize=7, colors=GREY_TEXT)
    ax.set_xlabel("درهم/كلغ   dh/kg", fontsize=7, color=GREY_TEXT)
    ax.grid(axis="x", alpha=0.2, linestyle="--")
    ax.set_facecolor(BG_CREAM)
    for spine in ax.spines.values():
        spine.set_visible(False)


def generate_dashboard(output_path="assets/dashboard_output.png"):
    """Generate the full market-price dashboard PNG."""
    fig = plt.figure(figsize=(14, 18), facecolor=BG_CREAM)

    # ── Header ─────────────────────────────────────────────────────────────
    header_ax = fig.add_axes([0, 0.92, 1, 0.08], facecolor=HEADER_GREEN)
    for spine in header_ax.spines.values():
        spine.set_visible(False)
    header_ax.set_xticks([])
    header_ax.set_yticks([])

    header_ax.text(0.50, 0.70,
                   "ثمن البيع بالجملة  ·  PRIX DE GROS",
                   fontsize=20, fontweight="bold", color=WHITE,
                   ha="center", va="center", transform=header_ax.transAxes)
    header_ax.text(0.50, 0.30,
                   f"{MARKET}   —   {REPORT_DATE}",
                   fontsize=11, color="#C8E6C9",
                   ha="center", va="center", transform=header_ax.transAxes)

    # Date badge
    badge = FancyBboxPatch((0.88, 0.15), 0.10, 0.70,
                           boxstyle="round,pad=0.01",
                           facecolor=HEADER_GOLD, edgecolor="white",
                           linewidth=2, transform=header_ax.transAxes, zorder=10)
    header_ax.add_patch(badge)
    header_ax.text(0.93, 0.50, REPORT_DATE,
                   fontsize=12, fontweight="bold", color=WHITE,
                   ha="center", va="center", transform=header_ax.transAxes, zorder=11)

    # ── Légumes section ────────────────────────────────────────────────────
    ax_legumes = fig.add_axes([0.06, 0.50, 0.70, 0.40], facecolor=BG_CREAM)
    _draw_section(ax_legumes, LEGUMES, max_x=12.0,
                  section_title_fr="LÉGUMES", section_title_ar="الخضر",
                  title_color=GREEN_DARK)

    # ── Fruits section ─────────────────────────────────────────────────────
    ax_fruits = fig.add_axes([0.06, 0.10, 0.70, 0.38], facecolor=BG_CREAM)
    _draw_section(ax_fruits, FRUITS, max_x=50.0,
                  section_title_fr="FRUITS", section_title_ar="الفواكه",
                  title_color=ORANGE)

    # ── Meat footer ────────────────────────────────────────────────────────
    meat_ax = fig.add_axes([0, 0.0, 1, 0.09], facecolor=MEAT_BG)
    for spine in meat_ax.spines.values():
        spine.set_visible(False)
    meat_ax.set_xticks([])
    meat_ax.set_yticks([])

    meat_ax.text(0.50, 0.80,
                 "مجازر الدار البيضاء  ·  LES ABATTOIRS DE CASABLANCA  —  02/03/2026",
                 fontsize=10, fontweight="bold", color="#6B4226",
                 ha="center", va="center", transform=meat_ax.transAxes)

    # Bovin
    bovin_box = FancyBboxPatch((0.15, 0.10), 0.28, 0.55,
                                boxstyle="round,pad=0.02",
                                facecolor=RED_DARK, edgecolor="white",
                                linewidth=1.5, transform=meat_ax.transAxes)
    meat_ax.add_patch(bovin_box)
    meat_ax.text(0.29, 0.38,
                 "BOVIN  لحم بقري   72 – 95  درهم/كلغ",
                 fontsize=9, fontweight="bold", color=WHITE,
                 ha="center", va="center", transform=meat_ax.transAxes)

    # Ovin
    ovin_box = FancyBboxPatch((0.55, 0.10), 0.28, 0.55,
                               boxstyle="round,pad=0.02",
                               facecolor="#8B4513", edgecolor="white",
                               linewidth=1.5, transform=meat_ax.transAxes)
    meat_ax.add_patch(ovin_box)
    meat_ax.text(0.69, 0.38,
                 "OVIN  لحم غنمي   105 – 115  درهم/كلغ",
                 fontsize=9, fontweight="bold", color=WHITE,
                 ha="center", va="center", transform=meat_ax.transAxes)

    # ── Legend ──────────────────────────────────────────────────────────────
    legend_ax = fig.add_axes([0.78, 0.45, 0.18, 0.06], facecolor=BG_CREAM)
    for spine in legend_ax.spines.values():
        spine.set_visible(False)
    legend_ax.set_xticks([])
    legend_ax.set_yticks([])

    patches = [
        mpatches.Patch(color=GREEN_DARK,  label="Prix minimum"),
        mpatches.Patch(color=YELLOW,      label="Prix moyen"),
        mpatches.Patch(color=RED_DARK,    label="Prix maximum"),
    ]
    legend_ax.legend(handles=patches, loc="center", fontsize=7,
                     frameon=True, fancybox=True, shadow=True,
                     facecolor=WHITE, edgecolor="#cccccc",
                     title="Légende", title_fontsize=8)

    # ── Price summary table ────────────────────────────────────────────────
    summary_ax = fig.add_axes([0.78, 0.15, 0.20, 0.28], facecolor=WHITE)
    for spine in summary_ax.spines.values():
        spine.set_edgecolor("#cccccc")

    # Build summary data
    all_items = LEGUMES + FRUITS
    commodities = [it[0] for it in all_items]
    min_prices  = [it[2] for it in all_items]
    max_prices  = [it[3] for it in all_items]
    spreads     = [mx - mn for mn, mx in zip(min_prices, max_prices)]

    # Find highest-spread items
    top_volatile = sorted(zip(commodities, spreads, max_prices),
                          key=lambda x: -x[1])[:5]

    summary_ax.set_xlim(0, 1)
    summary_ax.set_ylim(0, 1)
    summary_ax.set_xticks([])
    summary_ax.set_yticks([])
    summary_ax.set_title("Top 5 — Volatilité", fontsize=9, fontweight="bold",
                         color=HEADER_GREEN, pad=8)

    headers = ["Produit", "Spread", "Max"]
    for j, h in enumerate(headers):
        summary_ax.text(0.05 + j * 0.35, 0.92, h,
                        fontsize=7, fontweight="bold", color=GREY_TEXT, va="top")

    for i, (name, spread, mx) in enumerate(top_volatile):
        y = 0.82 - i * 0.15
        color = RED_DARK if spread > 10 else ORANGE if spread > 4 else GREY_TEXT
        summary_ax.text(0.05, y, name, fontsize=6.5, va="top", color=GREY_TEXT)
        summary_ax.text(0.40, y, f"{spread:.1f}", fontsize=6.5, va="top",
                        fontweight="bold", color=color)
        summary_ax.text(0.75, y, f"{mx:.1f}", fontsize=6.5, va="top", color=GREY_TEXT)
        # Divider line
        summary_ax.axhline(y=y - 0.04, xmin=0.03, xmax=0.97,
                           color="#eeeeee", linewidth=0.5)

    # ── Stats panel ────────────────────────────────────────────────────────
    stats_ax = fig.add_axes([0.78, 0.52, 0.20, 0.12], facecolor=WHITE)
    for spine in stats_ax.spines.values():
        spine.set_edgecolor("#cccccc")
    stats_ax.set_xlim(0, 1)
    stats_ax.set_ylim(0, 1)
    stats_ax.set_xticks([])
    stats_ax.set_yticks([])

    total_items = len(all_items)
    avg_min = np.mean(min_prices)
    avg_max = np.mean(max_prices)
    avg_spread = np.mean(spreads)

    stats = [
        ("Produits",       f"{total_items}"),
        ("Moy. Min",       f"{avg_min:.2f} dh"),
        ("Moy. Max",       f"{avg_max:.2f} dh"),
        ("Spread Moy.",    f"{avg_spread:.2f} dh"),
    ]
    stats_ax.set_title("Résumé du Marché", fontsize=9, fontweight="bold",
                       color=HEADER_GREEN, pad=8)
    for i, (label, val) in enumerate(stats):
        y = 0.85 - i * 0.22
        stats_ax.text(0.08, y, label, fontsize=7, color=GREY_TEXT, va="center")
        stats_ax.text(0.92, y, val, fontsize=8, fontweight="bold",
                      color=HEADER_GREEN, va="center", ha="right")

    # ── AgroGuard watermark ────────────────────────────────────────────────
    fig.text(0.50, 0.005, "AgroGuard — AI-Driven Food Security Platform  |  Data: Casablanca Wholesale Market",
             fontsize=7, color="#aaaaaa", ha="center", style="italic")

    # ── Save ───────────────────────────────────────────────────────────────
    fig.savefig(output_path, dpi=180, bbox_inches="tight",
                facecolor=fig.get_facecolor(), edgecolor="none")
    plt.close(fig)
    print(f"[AgroGuard] Dashboard saved → {output_path}")
    return output_path


# ═══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    generate_dashboard()
