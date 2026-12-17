import os
import textwrap
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

file = "superstoreSales.csv"
if not os.path.exists(file):
    print("Copy superstoreSales.csv into this folder first.")
    print("Download: https://raw.githubusercontent.com/curran/data/gh-pages/superstoreSales/superstoreSales.csv")
    raise SystemExit

df = pd.read_csv(file, encoding="latin1")
df = df.dropna(subset=["Sales", "Profit", "Discount"])
df["Month"] = pd.to_datetime(df["Order Date"]).dt.strftime("%Y-%m")


def short(v, _=None):
    if abs(v) >= 1e6:
        return "{:.1f}M".format(v / 1e6)
    return "{:.0f}K".format(v / 1e3)


print("Order lines:", len(df))
print("Total sales: {:,.0f}".format(df["Sales"].sum()))
print("Total profit: {:,.0f}".format(df["Profit"].sum()))
print("Average discount: {:.2f}%".format(df["Discount"].mean() * 100))

BG, CARD, TEXT, MUTED, GRID = "#1b1b1d", "#262629", "#f3f4f6", "#9ca3af", "#3a3a3f"
COLORS = ["#4f8ef7", "#5fd0f0", "#8b83f5", "#c77df5", "#e879c4", "#f59e4f"]
plt.rcParams.update({"text.color": TEXT, "xtick.color": MUTED, "ytick.color": MUTED})

fig = plt.figure(figsize=(16, 12), facecolor=BG)
gs = fig.add_gridspec(3, 12, height_ratios=[0.5, 2, 2], hspace=0.75, wspace=3,
                      left=0.04, right=0.97, top=0.93, bottom=0.07)
fig.text(0.04, 0.96, "Superstore sales dashboard", fontsize=18, fontweight="bold", va="center")


def style(ax, title, pie=False):
    ax.set_title(title, loc="left", color=MUTED, fontsize=10, pad=8)
    for s in ax.spines.values():
        s.set_visible(False)
    if pie:
        p = ax.get_position()
        fig.patches.append(plt.Rectangle((p.x0 - 0.005, p.y0 - 0.01), p.width + 0.01, p.height + 0.04,
                                         transform=fig.transFigure, color=CARD, zorder=-1))
    else:
        ax.set_facecolor(CARD)


def bar_chart(ax, series, color, title, rotation, width=14):
    style(ax, title)
    ax.bar(range(len(series)), series.values, color=color)
    ax.yaxis.set_major_formatter(FuncFormatter(short))
    ax.set_xticks(range(len(series)))
    ax.set_xticklabels([textwrap.fill(x, width) for x in series.index], rotation=rotation,
                       ha="right" if rotation else "center", fontsize=8)
    ax.grid(axis="y", color=GRID)
    ax.set_axisbelow(True)


kpis = [("Total sales", short(df["Sales"].sum())),
        ("Total profit", short(df["Profit"].sum())),
        ("Average discount", "{:.2f}%".format(df["Discount"].mean() * 100))]
for i, (label, value) in enumerate(kpis):
    ax = fig.add_subplot(gs[0, i * 4:i * 4 + 4])
    ax.set_facecolor(CARD)
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    ax.text(0.05, 0.68, label, color=MUTED, fontsize=11, transform=ax.transAxes)
    ax.text(0.05, 0.2, value, fontsize=24, fontweight="bold", transform=ax.transAxes)

sub = df.groupby("Product Sub-Category")["Sales"].sum().sort_values(ascending=False)
bar_chart(fig.add_subplot(gs[1, :7]), sub, COLORS[0], "Sales by sub-category", 55, 12)

ax = fig.add_subplot(gs[1, 7:])
style(ax, "Sales by category", pie=True)
cat = df.groupby("Product Category")["Sales"].sum()
ax.pie(cat, labels=cat.index, colors=COLORS, autopct="%1.1f%%",
       textprops={"color": TEXT}, wedgeprops={"edgecolor": CARD})

reg = df.groupby("Region")["Sales"].sum().sort_values(ascending=False)
bar_chart(fig.add_subplot(gs[2, :4]), reg, COLORS[1], "Sales by region", 40)

ax = fig.add_subplot(gs[2, 4:8])
style(ax, "Profit by customer segment", pie=True)
seg = df.groupby("Customer Segment")["Profit"].sum()
ax.pie(seg, labels=seg.index, colors=COLORS[2:], autopct="%1.1f%%", pctdistance=0.78,
       textprops={"color": TEXT}, wedgeprops={"width": 0.45, "edgecolor": CARD})

ax = fig.add_subplot(gs[2, 8:])
style(ax, "Monthly sales and profit")
month = df.groupby("Month").agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
ax.plot(month.index, month["Sales"], color=COLORS[0], label="Sales")
ax.plot(month.index, month["Profit"], color=COLORS[5], label="Profit")
ax.set_xticks(range(0, len(month), 12))
ax.set_xticklabels(month.index[::12], rotation=30)
ax.yaxis.set_major_formatter(FuncFormatter(short))
ax.grid(axis="y", color=GRID)
ax.legend(frameon=False, loc="upper right")

plt.savefig("superstore_dashboard.png", dpi=130, facecolor=BG)
plt.show()
