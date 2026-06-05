import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch

fig, ax = plt.subplots(figsize=(18, 12))
ax.set_xlim(0, 18)
ax.set_ylim(0, 12)
ax.axis('off')
fig.patch.set_facecolor('#F0F4F8')
ax.set_facecolor('#F0F4F8')

def draw_entity(ax, x, y, w, h, title, pk_fields, fk_fields, normal_fields, color):
    # Shadow
    ax.add_patch(FancyBboxPatch((x+0.08, y-h-0.08), w, h,
        boxstyle="round,pad=0.1", facecolor='#AAAAAA', edgecolor='none', zorder=1))
    # Main box
    ax.add_patch(FancyBboxPatch((x, y-h), w, h,
        boxstyle="round,pad=0.1", facecolor='white', edgecolor=color, linewidth=2.5, zorder=2))
    # Header
    header_h = 0.55
    ax.add_patch(FancyBboxPatch((x, y-header_h), w, header_h,
        boxstyle="round,pad=0.05", facecolor=color, edgecolor=color, linewidth=0, zorder=3))
    ax.text(x+w/2, y-header_h/2, title, ha='center', va='center',
        fontsize=12, fontweight='bold', color='white', zorder=4)

    row_h = 0.42
    current_y = y - header_h - 0.1

    # PK fields
    for field in pk_fields:
        ax.add_patch(FancyBboxPatch((x+0.1, current_y-row_h+0.04), w-0.2, row_h-0.05,
            boxstyle="round,pad=0.03", facecolor='#FFF9C4', edgecolor='#F9A825', linewidth=1, zorder=3))
        ax.text(x+0.35, current_y-row_h/2+0.02, "PK", fontsize=7, fontweight='bold',
            color='#F57F17', va='center', zorder=4)
        ax.text(x+0.65, current_y-row_h/2+0.02, field, fontsize=9, va='center',
            color='#1A1A1A', fontweight='bold', zorder=4)
        current_y -= row_h

    # Divider
    ax.plot([x+0.1, x+w-0.1], [current_y+0.1, current_y+0.1], color='#DDDDDD', linewidth=1, zorder=3)

    # FK fields
    for field in fk_fields:
        ax.add_patch(FancyBboxPatch((x+0.1, current_y-row_h+0.04), w-0.2, row_h-0.05,
            boxstyle="round,pad=0.03", facecolor='#E8F5E9', edgecolor='#43A047', linewidth=1, zorder=3))
        ax.text(x+0.35, current_y-row_h/2+0.02, "FK", fontsize=7, fontweight='bold',
            color='#2E7D32', va='center', zorder=4)
        ax.text(x+0.65, current_y-row_h/2+0.02, field, fontsize=9, va='center',
            color='#1A1A1A', zorder=4)
        current_y -= row_h

    # Divider
    if normal_fields:
        ax.plot([x+0.1, x+w-0.1], [current_y+0.1, current_y+0.1], color='#DDDDDD', linewidth=1, zorder=3)

    # Normal fields
    for field in normal_fields:
        ax.text(x+0.3, current_y-row_h/2+0.02, field, fontsize=9, va='center',
            color='#333333', zorder=4)
        current_y -= row_h

def draw_relationship(ax, x1, y1, x2, y2, label1, label2, color="#666666"):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(arrowstyle="-|>", color=color, lw=2.0,
        connectionstyle="arc3,rad=0.0"), zorder=5)
    ax.text(x1+0.15, y1+0.15, label1, fontsize=9, color=color, fontweight='bold')
    ax.text(x2-0.3, y2+0.15, label2, fontsize=9, color=color, fontweight='bold')

# ── TEAMS ──
draw_entity(ax, 0.5, 11.0, 3.5, 2.0,
    "TEAMS",
    ["team_id   INTEGER"],
    [],
    ["team_name   TEXT UNIQUE NOT NULL"],
    "#1565C0"
)

# ── MATCHES ──
draw_entity(ax, 7.0, 11.0, 4.0, 4.5,
    "MATCHES",
    ["match_id   INTEGER"],
    ["home_team_id   → TEAMS", "away_team_id   → TEAMS"],
    ["match_date   TEXT NOT NULL",
     "stage   TEXT NOT NULL",
     "home_score   INT CHECK ≥ 0",
     "away_score   INT CHECK ≥ 0"],
    "#C62828"
)

# ── PLAYERS ──
draw_entity(ax, 0.5, 6.5, 3.5, 2.5,
    "PLAYERS",
    ["player_id   INTEGER"],
    ["team_id   → TEAMS"],
    ["player_name   TEXT NOT NULL"],
    "#2E7D32"
)

# ── EVENTS ──
draw_entity(ax, 7.0, 5.5, 4.0, 4.5,
    "EVENTS",
    ["event_id   TEXT"],
    ["match_id   → MATCHES",
     "player_id   → PLAYERS",
     "team_id   → TEAMS"],
    ["event_type   TEXT NOT NULL",
     "minute   INTEGER NOT NULL",
     "outcome   TEXT"],
    "#6A1B9A"
)

# ── LIDHJET ──
# Teams → Matches (home)
draw_relationship(ax, 4.0, 10.2, 7.0, 10.5, "1", "N", "#1565C0")
# Teams → Matches (away)
draw_relationship(ax, 4.0, 9.8, 7.0, 9.8, "1", "N", "#C62828")
# Teams → Players
draw_relationship(ax, 2.25, 9.0, 2.25, 6.5, "1", "N", "#2E7D32")
# Teams → Events
draw_relationship(ax, 4.0, 5.5, 7.0, 3.8, "1", "N", "#6A1B9A")
# Matches → Events
draw_relationship(ax, 9.0, 6.5, 9.0, 5.5, "1", "N", "#C62828")
# Players → Events
draw_relationship(ax, 4.0, 5.2, 7.0, 3.2, "1", "N", "#2E7D32")

# ── LEGENDA ──
legend_x, legend_y = 12.5, 11.0
ax.add_patch(FancyBboxPatch((legend_x, legend_y-3.8), 5.0, 3.8,
    boxstyle="round,pad=0.2", facecolor='white', edgecolor='#CCCCCC', linewidth=1.5, zorder=2))
ax.text(legend_x+2.5, legend_y-0.4, "LEGJENDA", ha='center', fontsize=11,
    fontweight='bold', color='#333333')

items = [
    ("#FFF9C4", "#F9A825", "Primary Key (PK) — Identifikues unik"),
    ("#E8F5E9", "#43A047", "Foreign Key (FK) — Lidhje me tabelë tjetër"),
    ("white", "#666666", "Fushë normale — Atribut i thjeshtë"),
]
for i, (bg, border, label) in enumerate(items):
    iy = legend_y - 1.0 - i*0.8
    ax.add_patch(FancyBboxPatch((legend_x+0.3, iy-0.25), 0.8, 0.4,
        boxstyle="round,pad=0.05", facecolor=bg, edgecolor=border, linewidth=1.5))
    ax.text(legend_x+1.3, iy, label, fontsize=9, va='center', color='#333333')

ax.add_patch(FancyBboxPatch((legend_x+0.3, legend_y-3.3), 0.8, 0.4,
    boxstyle="round,pad=0.05", facecolor='white', edgecolor='#666', linewidth=1.5))
ax.annotate("", xy=(legend_x+1.1, legend_y-3.1), xytext=(legend_x+0.3, legend_y-3.1),
    arrowprops=dict(arrowstyle="-|>", color="#666", lw=1.5))
ax.text(legend_x+1.3, legend_y-3.1, "Relacion 1 — N (One to Many)", fontsize=9, va='center')

# ── STATISTIKAT ──
stats_x, stats_y = 12.5, 6.8
ax.add_patch(FancyBboxPatch((stats_x, stats_y-4.5), 5.0, 4.5,
    boxstyle="round,pad=0.2", facecolor='white', edgecolor='#CCCCCC', linewidth=1.5, zorder=2))
ax.text(stats_x+2.5, stats_y-0.4, "STATISTIKAT E DB", ha='center',
    fontsize=11, fontweight='bold', color='#333333')
stats = [
    ("Teams:", "24 ekipe kombëtare", "#1565C0"),
    ("Matches:", "51 ndeshje (Euro 2024)", "#C62828"),
    ("Players:", "495 lojtarë", "#2E7D32"),
    ("Events:", "187,924 evente", "#6A1B9A"),
    ("Total records:", "188,594 rekorde", "#333333"),
]
for i, (label, value, color) in enumerate(stats):
    sy = stats_y - 1.1 - i*0.7
    ax.text(stats_x+0.4, sy, label, fontsize=9, fontweight='bold', color=color, va='center')
    ax.text(stats_x+2.2, sy, value, fontsize=9, color='#333333', va='center')

ax.text(9.0, 11.6, "ER Diagram — UEFA Euro 2024 Database (SQLite)",
    ha='center', fontsize=15, fontweight='bold', color='#1F4E79')
ax.text(9.0, 11.2, "NoSQL Databases Project — Vullnet Sherifi (131791) — SEEU 2025/26",
    ha='center', fontsize=10, color='#595959', style='italic')

plt.tight_layout()
plt.savefig("er_diagram.png", dpi=150, bbox_inches='tight')
plt.show()
print("✅ er_diagram.png u ruajt!")