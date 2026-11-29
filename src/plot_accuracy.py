"""
Accuracy Rate Visualization using Matplotlib
Topic: Student Attendance Patterns & Academic Performance

Library Module Used:
  matplotlib - Comprehensive 2D/3D plotting library for scientific visualization

Generates a multi-panel accuracy dashboard covering:
  1. Model Accuracy Comparison (R² Scores & Classification Accuracy)
  2. Attendance Tier-wise Prediction Accuracy (Avg GPA by Tier)
  3. Feature Correlation Strengths
  4. Attendance Rate vs Academic Performance Accuracy
"""

import os
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # Non-interactive backend for file output
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from matplotlib.patches import FancyBboxPatch


def load_metrics():
    """Load pre-computed model metrics from JSON."""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    metrics_path = os.path.join(base_dir, "models", "model_metrics.json")
    with open(metrics_path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_dataset():
    """Load student dataset for scatter analysis."""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_path = os.path.join(base_dir, "data", "student_attendance_performance.csv")
    return pd.read_csv(data_path)


def plot_accuracy_dashboard():
    """
    Creates a 2x2 matplotlib figure with four accuracy-focused subplots.
    Uses matplotlib.pyplot, matplotlib.ticker, and matplotlib.patches.
    """
    metrics = load_metrics()
    df = load_dataset()

    # ── Color Palette ──
    COLORS = {
        "primary":    "#2563EB",
        "secondary":  "#7C3AED",
        "success":    "#059669",
        "warning":    "#D97706",
        "danger":     "#DC2626",
        "tiers": ["#DC2626", "#F59E0B", "#3B82F6", "#10B981", "#6366F1"],
        "bg":         "#F8FAFC",
        "grid":       "#E2E8F0",
        "text_dark":  "#1E293B",
        "text_light": "#64748B"
    }

    # ── Create Figure ──
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.patch.set_facecolor(COLORS["bg"])
    fig.suptitle(
        "Accuracy Rate Dashboard — Student Attendance & Performance Analysis",
        fontsize=18, fontweight="bold", color=COLORS["text_dark"], y=0.98
    )

    # ═══════════════════════════════════════════════════════════════
    # SUBPLOT 1: Model Accuracy Comparison (Bar Chart)
    # ═══════════════════════════════════════════════════════════════
    ax1 = axes[0, 0]
    ax1.set_facecolor(COLORS["bg"])

    # Gather all available accuracy metrics
    model_names = []
    accuracy_values = []

    # Regression R² as accuracy proxy
    if "regression_model" in metrics:
        r2 = metrics["regression_model"]["r2_score"] * 100
        model_names.append("NumPy OLS\nRegression (R²)")
        accuracy_values.append(r2)

    if "regression_models" in metrics:
        if "linear_regression" in metrics["regression_models"]:
            lr_r2 = metrics["regression_models"]["linear_regression"]["r2_score"] * 100
            model_names.append("Linear\nRegression (R²)")
            accuracy_values.append(lr_r2)
        if "random_forest" in metrics["regression_models"]:
            rf_r2 = metrics["regression_models"]["random_forest"]["r2_score"] * 100
            model_names.append("Random Forest\nRegressor (R²)")
            accuracy_values.append(rf_r2)

    if "classification_model" in metrics:
        clf_acc = metrics["classification_model"]["accuracy"]
        model_names.append("RF Classifier\n(Risk Accuracy)")
        accuracy_values.append(clf_acc)

    bar_colors = [COLORS["primary"], COLORS["secondary"], COLORS["success"], COLORS["warning"]]
    bars = ax1.bar(
        model_names, accuracy_values,
        color=bar_colors[:len(model_names)],
        width=0.55, edgecolor="white", linewidth=1.5,
        zorder=3
    )

    # Value labels on bars
    for bar, val in zip(bars, accuracy_values):
        ax1.text(
            bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.8,
            f"{val:.2f}%", ha="center", va="bottom",
            fontsize=12, fontweight="bold", color=COLORS["text_dark"]
        )

    ax1.set_ylim(0, 110)
    ax1.set_ylabel("Accuracy / R² Score (%)", fontsize=11, color=COLORS["text_dark"])
    ax1.set_title("Model Accuracy Comparison", fontsize=14, fontweight="bold",
                  color=COLORS["text_dark"], pad=12)
    ax1.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.0f%%"))
    ax1.axhline(y=90, color=COLORS["danger"], linestyle="--", alpha=0.5, label="90% Threshold")
    ax1.legend(fontsize=9, loc="lower right")
    ax1.grid(axis="y", color=COLORS["grid"], linestyle="-", linewidth=0.8, zorder=0)
    ax1.tick_params(axis="x", labelsize=9)
    ax1.spines[["top", "right"]].set_visible(False)

    # ═══════════════════════════════════════════════════════════════
    # SUBPLOT 2: Attendance Tier Accuracy (GPA & Risk %)
    # ═══════════════════════════════════════════════════════════════
    ax2 = axes[0, 1]
    ax2.set_facecolor(COLORS["bg"])

    tier_data = metrics["tier_analysis"]
    tier_labels = [t["tier"].split("(")[0].strip() for t in tier_data]
    tier_gpas = [t["avg_gpa"] for t in tier_data]
    tier_risk = [t["high_risk_pct"] for t in tier_data]

    x_pos = np.arange(len(tier_labels))
    width = 0.35

    bars_gpa = ax2.bar(
        x_pos - width/2, tier_gpas, width,
        color=COLORS["tiers"], edgecolor="white", linewidth=1.2,
        label="Avg GPA", zorder=3
    )
    ax2_twin = ax2.twinx()
    bars_risk = ax2_twin.bar(
        x_pos + width/2, tier_risk, width,
        color=[c + "80" for c in ["#DC2626", "#F59E0B", "#3B82F6", "#10B981", "#6366F1"]],
        edgecolor="white", linewidth=1.2,
        label="High Risk %", zorder=3, hatch="///"
    )

    # Labels on GPA bars
    for bar, val in zip(bars_gpa, tier_gpas):
        ax2.text(
            bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.05,
            f"{val:.2f}", ha="center", va="bottom",
            fontsize=9, fontweight="bold", color=COLORS["text_dark"]
        )

    ax2.set_xticks(x_pos)
    ax2.set_xticklabels(tier_labels, fontsize=8, rotation=15, ha="right")
    ax2.set_ylabel("Average GPA", fontsize=11, color=COLORS["primary"])
    ax2_twin.set_ylabel("High Risk %", fontsize=11, color=COLORS["danger"])
    ax2.set_ylim(0, 4.5)
    ax2_twin.set_ylim(0, 120)
    ax2.set_title("Attendance Tier — GPA & Risk Rate", fontsize=14,
                  fontweight="bold", color=COLORS["text_dark"], pad=12)

    # Combined legend
    lines1, labels1 = ax2.get_legend_handles_labels()
    lines2, labels2 = ax2_twin.get_legend_handles_labels()
    ax2.legend(lines1 + lines2, labels1 + labels2, fontsize=9, loc="upper left")
    ax2.grid(axis="y", color=COLORS["grid"], linestyle="-", linewidth=0.8, zorder=0)
    ax2.spines[["top"]].set_visible(False)
    ax2_twin.spines[["top"]].set_visible(False)

    # ═══════════════════════════════════════════════════════════════
    # SUBPLOT 3: Feature Correlation Strengths (Horizontal Bar)
    # ═══════════════════════════════════════════════════════════════
    ax3 = axes[1, 0]
    ax3.set_facecolor(COLORS["bg"])

    corr = metrics["correlations"]
    corr_labels = {
        "attendance_to_gpa": "Attendance → GPA",
        "midterm_to_gpa":    "Midterm Score → GPA",
        "streak_to_gpa":     "Absence Streak → GPA",
        "study_to_gpa":      "Study Hours → GPA"
    }

    feat_names = []
    feat_vals = []
    for key in corr:
        feat_names.append(corr_labels.get(key, key))
        feat_vals.append(abs(corr[key]) * 100)  # Show as percentage strength

    # Sort by value
    sorted_pairs = sorted(zip(feat_vals, feat_names), reverse=True)
    feat_vals, feat_names = zip(*sorted_pairs)

    bar_colors_h = [
        COLORS["success"] if v >= 90 else COLORS["primary"] if v >= 80 else COLORS["warning"]
        for v in feat_vals
    ]

    hbars = ax3.barh(feat_names, feat_vals, color=bar_colors_h, height=0.5,
                     edgecolor="white", linewidth=1.5, zorder=3)

    for bar, val in zip(hbars, feat_vals):
        ax3.text(
            bar.get_width() + 1, bar.get_y() + bar.get_height() / 2,
            f"{val:.1f}%", ha="left", va="center",
            fontsize=11, fontweight="bold", color=COLORS["text_dark"]
        )

    ax3.set_xlim(0, 110)
    ax3.set_xlabel("Correlation Strength |r| (%)", fontsize=11, color=COLORS["text_dark"])
    ax3.set_title("Feature Correlation Accuracy", fontsize=14,
                  fontweight="bold", color=COLORS["text_dark"], pad=12)
    ax3.axvline(x=90, color=COLORS["danger"], linestyle="--", alpha=0.6, label="Strong (≥90%)")
    ax3.legend(fontsize=9, loc="lower right")
    ax3.grid(axis="x", color=COLORS["grid"], linestyle="-", linewidth=0.8, zorder=0)
    ax3.spines[["top", "right"]].set_visible(False)

    # ═══════════════════════════════════════════════════════════════
    # SUBPLOT 4: Attendance Rate vs GPA Scatter (Accuracy Trend)
    # ═══════════════════════════════════════════════════════════════
    ax4 = axes[1, 1]
    ax4.set_facecolor(COLORS["bg"])

    attendance = df["attendance_rate_pct"].values
    gpa = df["final_gpa"].values
    risk = df["risk_level"].values

    # Color by risk level
    colors_scatter = []
    for r in risk:
        if r == "High Risk":
            colors_scatter.append(COLORS["danger"])
        elif r == "Medium Risk":
            colors_scatter.append(COLORS["warning"])
        else:
            colors_scatter.append(COLORS["success"])

    ax4.scatter(
        attendance, gpa,
        c=colors_scatter, s=12, alpha=0.5, edgecolors="none", zorder=3
    )

    # Trend line using numpy polyfit
    z = np.polyfit(attendance, gpa, 1)
    p = np.poly1d(z)
    x_trend = np.linspace(attendance.min(), attendance.max(), 100)
    ax4.plot(x_trend, p(x_trend), color=COLORS["primary"], linewidth=2.5,
             linestyle="-", label=f"Trend (slope={z[0]:.4f})", zorder=4)

    # R² annotation
    r_val = float(np.corrcoef(attendance, gpa)[0, 1])
    ax4.annotate(
        f"r = {r_val:.4f}\nR² = {r_val**2:.4f}",
        xy=(0.05, 0.92), xycoords="axes fraction",
        fontsize=11, fontweight="bold", color=COLORS["primary"],
        bbox=dict(boxstyle="round,pad=0.4", facecolor="white", edgecolor=COLORS["primary"], alpha=0.9)
    )

    # Legend for risk levels
    from matplotlib.lines import Line2D
    legend_elements = [
        Line2D([0], [0], marker="o", color="w", markerfacecolor=COLORS["success"],
               markersize=8, label="Low Risk"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor=COLORS["warning"],
               markersize=8, label="Medium Risk"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor=COLORS["danger"],
               markersize=8, label="High Risk"),
    ]
    ax4.legend(handles=legend_elements, fontsize=9, loc="lower right")

    ax4.set_xlabel("Attendance Rate (%)", fontsize=11, color=COLORS["text_dark"])
    ax4.set_ylabel("Final GPA", fontsize=11, color=COLORS["text_dark"])
    ax4.set_title("Attendance Rate vs GPA — Accuracy Trend", fontsize=14,
                  fontweight="bold", color=COLORS["text_dark"], pad=12)
    ax4.grid(True, color=COLORS["grid"], linestyle="-", linewidth=0.8, zorder=0)
    ax4.spines[["top", "right"]].set_visible(False)

    # ── Final Layout ──
    plt.tight_layout(rect=[0, 0.02, 1, 0.95])

    # Save figure
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    output_path = os.path.join(base_dir, "accuracy_rate_chart.png")
    fig.savefig(output_path, dpi=200, bbox_inches="tight", facecolor=fig.get_facecolor())
    print(f"[matplotlib] Accuracy rate chart saved to: {output_path}")
    plt.close(fig)

    return output_path


if __name__ == "__main__":
    output = plot_accuracy_dashboard()
    print(f"Done! Chart exported to: {output}")

