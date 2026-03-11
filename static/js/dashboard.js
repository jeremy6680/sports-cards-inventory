/* =============================================================
   dashboard.js — Card Vault client-side logic
   Handles: Chart.js rendering, tab switching, collection table
   ============================================================= */

/* ── Chart.js shared defaults ── */
Chart.defaults.font.family = "'DM Sans', sans-serif";
Chart.defaults.font.size = 12;
Chart.defaults.color = "#888884";

const PALETTE = [
    "#2563EB",
    "#0EA5E9",
    "#6366F1",
    "#8B5CF6",
    "#EC4899",
    "#F59E0B",
    "#10B981",
    "#EF4444",
    "#14B8A6",
    "#F97316",
];

/* ── Tab switching ── */
const tabBtns = document.querySelectorAll(".tab-btn");
const tabPanels = document.querySelectorAll(".tab-panel");

tabBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
        tabBtns.forEach((b) => {
            b.className =
                "tab-btn px-4 py-1.5 text-sm font-medium rounded-lg transition-colors text-muted hover:text-ink";
        });
        btn.className =
            "tab-btn px-4 py-1.5 text-sm font-medium rounded-lg transition-colors bg-card text-ink shadow-sm";
        const target = btn.dataset.tab;
        tabPanels.forEach((p) => p.classList.remove("active"));
        document.getElementById(`tab-${target}`)?.classList.add("active");
    });
});

/* ── Smooth navbar scroll ── */
document.querySelectorAll('a[href^="#"]').forEach((link) => {
    link.addEventListener("click", (e) => {
        e.preventDefault();
        document
            .querySelector(link.getAttribute("href"))
            ?.scrollIntoView({ behavior: "smooth", block: "start" });
    });
});

/* ── Fetch + render chart helper ──
   AUTH_HEADER is injected by the Jinja2 template before this script loads.
── */
async function renderChart(endpoint, canvasId, buildFn) {
    try {
        const res = await fetch(endpoint, {
            headers: { Authorization: window.AUTH_HEADER },
        });
        if (!res.ok) {
            console.warn(endpoint, res.status, res.statusText);
            return;
        }
        const data = await res.json();
        if (data.error) {
            console.warn(endpoint, data.error);
            return;
        }
        const ctx = document.getElementById(canvasId)?.getContext("2d");
        if (ctx) buildFn(ctx, data);
    } catch (err) {
        console.error("Chart error:", endpoint, err);
    }
}

/* ── Helper: inject insight text below a chart ── */
function setInsight(id, text) {
    const el = document.getElementById(id);
    if (el && text) el.textContent = text;
}

/* ── Sport chart (doughnut) ── */
renderChart("/charts/sport", "chart-sport", (ctx, data) => {
    new Chart(ctx, {
        type: "doughnut",
        data: {
            labels: data.labels,
            datasets: [
                {
                    data: data.datasets[0].data,
                    backgroundColor: PALETTE,
                    borderWidth: 2,
                    borderColor: "#fff",
                },
            ],
        },
        options: {
            cutout: "65%",
            plugins: {
                legend: {
                    position: "right",
                    labels: { boxWidth: 10, padding: 12 },
                },
            },
            animation: { animateRotate: true, duration: 600 },
        },
    });
    const total = data.datasets[0].data.reduce((a, b) => a + b, 0);
    const top = data.labels[0];
    const topN = data.datasets[0].data[0];
    setInsight(
        "insight-sport",
        `${total} cards across ${data.labels.length} sport${data.labels.length > 1 ? "s" : ""}. ` +
        `${top} leads with ${topN} card${topN > 1 ? "s" : ""}.`,
    );
});

/* ── Investment by sport (doughnut) ── */
renderChart(
    "/charts/investment-by-sport",
    "chart-investment-sport",
    (ctx, data) => {
        new Chart(ctx, {
            type: "doughnut",
            data: {
                labels: data.labels,
                datasets: [
                    {
                        data: data.datasets[0].data,
                        backgroundColor: PALETTE,
                        borderWidth: 2,
                        borderColor: "#fff",
                    },
                ],
            },
            options: {
                cutout: "65%",
                plugins: {
                    legend: {
                        position: "right",
                        labels: { boxWidth: 10, padding: 12 },
                    },
                    tooltip: {
                        callbacks: {
                            label: (item) => ` €${item.parsed.toFixed(2)}`,
                        },
                    },
                },
                animation: { animateRotate: true, duration: 600 },
            },
        });
        setInsight("insight-investment-sport", data.insight || "");
    },
);

/* ── Player chart (horizontal bar) ── */
renderChart("/charts/player", "chart-player", (ctx, data) => {
    new Chart(ctx, {
        type: "bar",
        data: {
            labels: data.labels,
            datasets: [
                {
                    data: data.datasets[0].data,
                    backgroundColor: PALETTE[0] + "CC",
                    borderColor: PALETTE[0],
                    borderWidth: 1,
                    borderRadius: 4,
                },
            ],
        },
        options: {
            indexAxis: "y",
            plugins: { legend: { display: false } },
            scales: {
                x: { grid: { color: "#E8E8E4" }, ticks: { stepSize: 1 } },
                y: { grid: { display: false } },
            },
            animation: { duration: 600 },
        },
    });
    const topPlayer = data.labels[data.labels.length - 1];
    const topCount = data.datasets[0].data[data.datasets[0].data.length - 1];
    setInsight(
        "insight-player",
        `${topPlayer} has the most cards in the collection (${topCount}).`,
    );
});

/* ── Grading breakdown (doughnut) ── */
renderChart("/charts/grading", "chart-grading", (ctx, data) => {
    new Chart(ctx, {
        type: "doughnut",
        data: {
            labels: data.labels,
            datasets: [
                {
                    data: data.datasets[0].data,
                    backgroundColor: PALETTE,
                    borderWidth: 2,
                    borderColor: "#fff",
                },
            ],
        },
        options: {
            cutout: "65%",
            plugins: {
                legend: {
                    position: "right",
                    labels: { boxWidth: 10, padding: 12 },
                },
            },
            animation: { animateRotate: true, duration: 600 },
        },
    });
    setInsight("insight-grading", data.insight || "");
});

/* ── Year chart (line) ── */
renderChart("/charts/year", "chart-year", (ctx, data) => {
    new Chart(ctx, {
        type: "line",
        data: {
            labels: data.labels,
            datasets: [
                {
                    data: data.datasets[0].data,
                    borderColor: PALETTE[0],
                    backgroundColor: PALETTE[0] + "18",
                    borderWidth: 2,
                    pointRadius: 4,
                    pointBackgroundColor: PALETTE[0],
                    fill: true,
                    tension: 0.3,
                },
            ],
        },
        options: {
            plugins: { legend: { display: false } },
            scales: {
                x: { grid: { color: "#E8E8E4" } },
                y: { grid: { color: "#E8E8E4" }, beginAtZero: true },
            },
            animation: { duration: 600 },
        },
    });
    const peakYear =
        data.labels[
        data.datasets[0].data.indexOf(Math.max(...data.datasets[0].data))
        ];
    const peakCount = Math.max(...data.datasets[0].data);
    setInsight(
        "insight-year",
        `Most cards are from ${peakYear} (${peakCount} card${peakCount > 1 ? "s" : ""}). ` +
        `Collection spans ${data.labels.length} distinct release year${data.labels.length > 1 ? "s" : ""}.`,
    );
});

/* ── Value distribution (bar histogram) ── */
renderChart("/charts/value-distribution", "chart-value", (ctx, data) => {
    new Chart(ctx, {
        type: "bar",
        data: {
            labels: data.labels,
            datasets: [
                {
                    data: data.datasets[0].data,
                    backgroundColor: PALETTE[2] + "AA",
                    borderColor: PALETTE[2],
                    borderWidth: 1,
                    borderRadius: 3,
                },
            ],
        },
        options: {
            plugins: { legend: { display: false } },
            scales: {
                x: { display: false },
                y: { grid: { color: "#E8E8E4" }, beginAtZero: true },
            },
            animation: { duration: 600 },
        },
    });
    const excluded = data.excluded_count || 0;
    const note =
        excluded > 0
            ? `Outlier filter applied — ${excluded} high-value card${excluded > 1 ? "s" : ""} not shown to preserve scale.`
            : "All card values included.";
    setInsight("insight-value", note);
});

/* ── ROI by purchase venue (horizontal bar) ── */
renderChart("/charts/roi-by-venue", "chart-roi-venue", (ctx, data) => {
    const colors = data.datasets[0].data.map((v) =>
        v >= 0 ? PALETTE[6] + "CC" : PALETTE[7] + "CC",
    );
    const borders = data.datasets[0].data.map((v) =>
        v >= 0 ? PALETTE[6] : PALETTE[7],
    );
    new Chart(ctx, {
        type: "bar",
        data: {
            labels: data.labels,
            datasets: [
                {
                    data: data.datasets[0].data,
                    backgroundColor: colors,
                    borderColor: borders,
                    borderWidth: 1,
                    borderRadius: 4,
                },
            ],
        },
        options: {
            indexAxis: "y",
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: (item) =>
                            ` ${item.parsed.x > 0 ? "+" : ""}${item.parsed.x.toFixed(1)} %`,
                    },
                },
            },
            scales: {
                x: {
                    grid: { color: "#E8E8E4" },
                    ticks: { callback: (v) => `${v > 0 ? "+" : ""}${v}%` },
                },
                y: { grid: { display: false } },
            },
            animation: { duration: 600 },
        },
    });
    setInsight("insight-roi-venue", data.insight || "");
});

/* ── Realised vs Unrealised P&L (grouped bar) ── */
renderChart("/charts/pnl-status", "chart-pnl", (ctx, data) => {
    new Chart(ctx, {
        type: "bar",
        data: {
            labels: data.labels,
            datasets: [
                {
                    label: "Realised P&L",
                    data: data.datasets[0].data,
                    backgroundColor: PALETTE[6] + "CC",
                    borderColor: PALETTE[6],
                    borderWidth: 1,
                    borderRadius: 4,
                },
                {
                    label: "Unrealised P&L",
                    data: data.datasets[1].data,
                    backgroundColor: PALETTE[0] + "CC",
                    borderColor: PALETTE[0],
                    borderWidth: 1,
                    borderRadius: 4,
                },
            ],
        },
        options: {
            plugins: {
                legend: {
                    position: "top",
                    labels: { boxWidth: 10, padding: 12 },
                },
                tooltip: {
                    callbacks: {
                        label: (item) =>
                            ` ${item.dataset.label}: €${item.parsed.y.toFixed(0)}`,
                    },
                },
            },
            scales: {
                x: { grid: { display: false } },
                y: {
                    grid: { color: "#E8E8E4" },
                    ticks: { callback: (v) => `€${v}` },
                },
            },
            animation: { duration: 600 },
        },
    });
    setInsight("insight-pnl", data.insight || "");
});

/* =============================================================
   INTERACTIVE COLLECTION TABLE
   ============================================================= */
(async () => {
    /* ─ 1. Fetch all cards ─ */
    let ALL_CARDS = [];
    try {
        const res = await fetch("/api/cards", {
            headers: { Authorization: window.AUTH_HEADER },
        });
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        ALL_CARDS = await res.json();
    } catch (err) {
        document.getElementById("collection-tbody").innerHTML =
            `<tr><td colspan="12" class="px-4 py-8 text-center text-loss text-sm">Failed to load cards: ${err.message}</td></tr>`;
        return;
    }

    /* ─ 2. Populate sport filter dropdown ─ */
    const sports = [
        ...new Set(ALL_CARDS.map((c) => c.sport).filter(Boolean)),
    ].sort();
    const sportSel = document.getElementById("filter-sport");
    sports.forEach((s) => {
        const opt = document.createElement("option");
        opt.value = s;
        opt.textContent = s;
        sportSel.appendChild(opt);
    });

    /* ─ 3. Sort state ─ */
    let sortCol = null;
    let sortDir = "asc";

    /* ─ 4. Render helpers ─ */
    const fmtEur = (v) => (v != null ? `€${v.toFixed(2)}` : "—");
    const fmtPct = (v) =>
        v != null ? `${v >= 0 ? "+" : ""}${v.toFixed(1)} %` : "—";
    const esc = (s) =>
        s == null
            ? ""
            : String(s)
                .replace(/&/g, "&amp;")
                .replace(/</g, "&lt;")
                .replace(/>/g, "&gt;");

    function buildAttrs(card) {
        const badges = [];
        if (card.is_rookie)
            badges.push(
                `<span class="inline-block px-1.5 py-0.5 text-[10px] font-semibold rounded bg-accent/10 text-accent">RC</span>`,
            );
        if (card.is_numbered)
            badges.push(
                `<span class="inline-block px-1.5 py-0.5 text-[10px] font-semibold rounded bg-purple-100 text-purple-700" title="${esc(card.numbered_run)}">#/${card.numbered_run ? card.numbered_run.split("/").pop() : "?"}</span>`,
            );
        if (card.is_sold)
            badges.push(
                `<span class="inline-block px-1.5 py-0.5 text-[10px] font-semibold rounded bg-surface text-muted border border-border">SOLD</span>`,
            );
        return badges.join(" ");
    }

    function glClasses(val) {
        if (val == null) return "text-muted";
        return val >= 0 ? "text-gain font-semibold" : "text-loss font-semibold";
    }

    function renderRows(cards) {
        if (!cards.length) {
            document.getElementById("collection-tbody").innerHTML =
                '<tr><td colspan="12" class="px-4 py-8 text-center text-muted text-sm">No cards match your filters.</td></tr>';
            document.getElementById("table-count").textContent = "0 cards";
            return;
        }
        document.getElementById("table-count").textContent =
            `${cards.length} card${cards.length > 1 ? "s" : ""}`;
        document.getElementById("collection-tbody").innerHTML = cards
            .map(
                (card) => `
      <tr class="data-row border-b border-border last:border-0 transition-colors">
        <td class="px-4 py-3 font-medium">${esc(card.player) || "—"}</td>
        <td class="px-4 py-3 text-muted">${esc(card.sport) || "—"}</td>
        <td class="px-4 py-3 text-muted">${esc(card.brand) || "—"}</td>
        <td class="px-4 py-3 font-mono text-xs">${card.year != null ? card.year : "—"}</td>
        <td class="px-4 py-3 text-muted text-xs">${esc(card.collection) || "—"}</td>
        <td class="px-4 py-3 font-mono text-xs">${esc(card.card_number) || "—"}</td>
        <td class="px-4 py-3">${buildAttrs(card)}</td>
        <td class="px-4 py-3 font-mono text-xs">${esc(card.grade) || "—"}</td>
        <td class="px-4 py-3 font-mono text-right text-muted">${fmtEur(card.investment)}</td>
        <td class="px-4 py-3 font-mono text-right">${fmtEur(card.value)}</td>
        <td class="px-4 py-3 font-mono text-right ${glClasses(card.gain_loss)}">${fmtEur(card.gain_loss)}</td>
        <td class="px-4 py-3 font-mono text-right ${glClasses(card.gain_loss_pct)}">${fmtPct(card.gain_loss_pct)}</td>
      </tr>`,
            )
            .join("");
    }

    /* ─ 5. Filter + sort pipeline ─ */
    function applyFilters() {
        const q = document.getElementById("table-search").value.toLowerCase();
        const sport = document.getElementById("filter-sport").value;
        const status = document.getElementById("filter-status").value;

        let filtered = ALL_CARDS.filter((card) => {
            if (q) {
                const haystack = [
                    card.player,
                    card.brand,
                    card.collection,
                    card.subset,
                    card.sport,
                    card.grade,
                ]
                    .filter(Boolean)
                    .join(" ")
                    .toLowerCase();
                if (!haystack.includes(q)) return false;
            }
            if (sport && card.sport !== sport) return false;
            if (status === "held") return !card.is_sold;
            if (status === "sold") return card.is_sold;
            if (status === "rookie") return card.is_rookie;
            if (status === "graded") return card.grade && card.grade !== "Raw";
            if (status === "numbered") return card.is_numbered;
            return true;
        });

        if (sortCol) {
            filtered = [...filtered].sort((a, b) => {
                let av = a[sortCol],
                    bv = b[sortCol];
                if (av == null && bv == null) return 0;
                if (av == null) return 1;
                if (bv == null) return -1;
                if (typeof av === "string") av = av.toLowerCase();
                if (typeof bv === "string") bv = bv.toLowerCase();
                if (av < bv) return sortDir === "asc" ? -1 : 1;
                if (av > bv) return sortDir === "asc" ? 1 : -1;
                return 0;
            });
        }

        renderRows(filtered);
    }

    /* ─ 6. Sort header click handler ─ */
    document
        .querySelectorAll("#collection-table th.sortable")
        .forEach((th) => {
            th.addEventListener("click", () => {
                const col = th.dataset.col;
                if (sortCol === col) {
                    sortDir = sortDir === "asc" ? "desc" : "asc";
                } else {
                    sortCol = col;
                    sortDir = "asc";
                }
                document
                    .querySelectorAll("#collection-table th.sortable")
                    .forEach((h) => {
                        const icon = h.querySelector(".sort-icon");
                        if (h.dataset.col === sortCol) {
                            icon.textContent = sortDir === "asc" ? "↑" : "↓";
                            h.classList.add("text-ink");
                        } else {
                            icon.textContent = "↕";
                            h.classList.remove("text-ink");
                        }
                    });
                applyFilters();
            });
        });

    /* ─ 7. Wire up search + filter inputs ─ */
    document
        .getElementById("table-search")
        .addEventListener("input", applyFilters);
    document
        .getElementById("filter-sport")
        .addEventListener("change", applyFilters);
    document
        .getElementById("filter-status")
        .addEventListener("change", applyFilters);

    /* ─ 8. Initial render ─ */
    applyFilters();
})();