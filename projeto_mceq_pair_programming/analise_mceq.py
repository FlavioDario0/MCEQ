import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats

# 1. Carregamento e Limpeza Reprodutivel
files = [
    (2023, "2023 Paired Worklogs.csv"),
    (2024, "2024 Paired Worklogs.csv"),
    (2025, "2025 Paired Worklogs.csv"),
]

dfs = []
for year, fname in files:
    df = pd.read_csv(fname)
    df["Year"] = str(year)
    dfs.append(df)

raw = pd.concat(dfs, ignore_index=True)
clean = raw.dropna(subset=["UserId", "PairUserId", "Occurred"]).copy()
clean = clean[clean["UserId"] != clean["PairUserId"]].copy()
clean["Occurred_dt"] = pd.to_datetime(clean["Occurred"], errors="coerce")
clean = clean.dropna(subset=["Occurred_dt"])

# Agregacao por desenvolvedor (UserId) em cada coorte anual
dev_df = (
    clean.groupby(["Year", "UserId"])
    .agg(
        worklogs=("Occurred", "count"),
        distinct_partners=("PairUserId", "nunique"),
    )
    .reset_index()
)
dev_df.to_csv("dados_limpos_worklogs.csv", index=False)

# 2. Estatistica Descritiva
years = ["2023", "2024", "2025"]
groups = {y: dev_df[dev_df["Year"] == y]["worklogs"].values for y in years}

print("=== ESTATISTICA DESCRITIVA ===")
for y in years:
    arr = groups[y]
    q75, q25 = np.percentile(arr, [75, 25])
    _, p_sw = stats.shapiro(arr)
    print(
        f"Coorte {y}: n={len(arr)}, Media={np.mean(arr):.2f}, DP={np.std(arr, ddof=1):.2f}, "
        f"Mediana={np.median(arr):.1f}, IIQ={q75 - q25:.1f}, Shapiro p={p_sw:.4e}"
    )

# 3. Testes de Hipotese (alpha = 0.05)
lev_stat, lev_p = stats.levene(groups["2023"], groups["2024"], groups["2025"])
kw_stat, kw_p = stats.kruskal(groups["2023"], groups["2024"], groups["2025"])
N_total = len(dev_df)
eta2_H = (kw_stat - 3 + 1) / (N_total - 3)

print(f"\nLevene: W={lev_stat:.4f}, p={lev_p:.4f}")
print(f"Kruskal-Wallis: H={kw_stat:.4f}, p={kw_p:.4f}, eta2_H={eta2_H:.4f}")

# Pos-hoc Mann-Whitney U + Holm-Bonferroni + IC 95% Bootstrap
pairs = [("2023", "2024"), ("2023", "2025"), ("2024", "2025")]
rng = np.random.default_rng(2026)
raw_pvals, results = [], []

for y1, y2 in pairs:
    a, b = groups[y1], groups[y2]
    u_stat, p_val = stats.mannwhitneyu(a, b, alternative="two-sided")
    r_rb = (2 * u_stat) / (len(a) * len(b)) - 1
    boot_diffs = [
        np.median(rng.choice(a, len(a), replace=True))
        - np.median(rng.choice(b, len(b), replace=True))
        for _ in range(10000)
    ]
    ci_low, ci_high = np.percentile(boot_diffs, [2.5, 97.5])
    raw_pvals.append(p_val)
    results.append((y1, y2, u_stat, p_val, r_rb, ci_low, ci_high))

order = np.argsort(raw_pvals)
adj_pvals = np.zeros(len(raw_pvals))
for rank, idx in enumerate(order):
    adj_pvals[idx] = min(1.0, raw_pvals[idx] * (len(raw_pvals) - rank))
for i in range(1, len(order)):
    adj_pvals[order[i]] = max(adj_pvals[order[i]], adj_pvals[order[i - 1]])

print("\n=== POS-HOC (HOLM-BONFERRONI) ===")
for i, (y1, y2, u_stat, p_val, r_rb, ci_low, ci_high) in enumerate(results):
    print(
        f"{y1} vs {y2}: U={u_stat:.1f}, p_bruto={p_val:.4f}, p_Holm={adj_pvals[i]:.4f}, "
        f"r_rb={r_rb:.4f}, IC95%=[{ci_low:.1f}, {ci_high:.1f}]"
    )

# Analise Exploratoria: Spearman
rho, p_rho = stats.spearmanr(dev_df["distinct_partners"], dev_df["worklogs"])
print(f"\nExploratoria Spearman (distinct_partners vs worklogs): rho={rho:.4f}, p={p_rho:.4e}")

# 4. Figura 1
plt.rcParams.update({"font.size": 8.5, "font.family": "sans-serif"})
fig, ax = plt.subplots(figsize=(4.4, 2.8))
data_plot = [groups["2023"], groups["2024"], groups["2025"]]
labels_plot = ["2023\n(n = 79)", "2024\n(n = 96)", "2025\n(n = 87)"]
colors = ["#2b5c8f", "#3c8dad", "#d97724"]

bp = ax.boxplot(
    data_plot,
    widths=0.40,
    patch_artist=True,
    showfliers=False,
    medianprops=dict(color="#111111", linewidth=1.6),
)
ax.set_xticklabels(labels_plot)

for patch, c in zip(bp["boxes"], colors):
    patch.set_facecolor(c)
    patch.set_alpha(0.30)

rng_plot = np.random.default_rng(2026)
for idx, (arr, c) in enumerate(zip(data_plot, colors), start=1):
    jitter = rng_plot.normal(idx, 0.055, size=len(arr))
    ax.scatter(jitter, arr, color=c, alpha=0.72, s=14, edgecolors="white", linewidth=0.25, zorder=3)

ax.set_ylim(0, max(dev_df["worklogs"]) * 1.08)
ax.set_ylabel("Registros em Par\npor Desenvolvedor (contagem)")
ax.set_title("Sessoes de Pair Programming por Coorte", fontsize=9, fontweight="bold", pad=6)
ax.grid(axis="y", linestyle="--", alpha=0.35)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
plt.tight_layout()
plt.savefig("figura1_boxplot_worklogs.png", dpi=300)
print("\nFigura salva com sucesso: figura1_boxplot_worklogs.png")
