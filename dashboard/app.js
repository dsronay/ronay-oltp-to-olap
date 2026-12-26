async function initDashboard() {
  const res = await fetch("./data/dashboard_data.json");
  const data = await res.json();

  const fmtNum = (n) => (n === null || n === undefined ? "N/A" : Number(n).toLocaleString("en-US"));
  const fmtBrl = (n) => (
    n === null || n === undefined
      ? "N/A"
      : `BRL ${Number(n).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`
  );

  document.getElementById("meta-badge").textContent =
    `Refreshed: ${data.metadata.generated_at} | Window: ${data.metadata.date_range.min_order_timestamp || "N/A"} to ${data.metadata.date_range.max_order_timestamp || "N/A"}`;
  document.getElementById("disclaimer").textContent = data.metadata.source_disclaimer;

  const months = (data.monthly_trend || []).map((m) => m.year_month);
  const startSel = document.getElementById("filter-start-month");
  const endSel = document.getElementById("filter-end-month");
  const resetBtn = document.getElementById("filter-reset");
  const filterSummary = document.getElementById("filter-summary");

  months.forEach((m) => {
    startSel.add(new Option(m, m));
    endSel.add(new Option(m, m));
  });
  if (months.length) {
    startSel.value = months[0];
    endSel.value = months[months.length - 1];
  }

  const state = {
    startMonth: startSel.value,
    endMonth: endSel.value,
    trendMetric: "gmv",
    selectedCategory: null,
  };

  const renderKpis = (containerId, cards) => {
    const el = document.getElementById(containerId);
    el.innerHTML = cards.map((c) => `
      <div class="kpi-card">
        <div class="kpi-label">${c.label}</div>
        <div class="kpi-value">${c.value}</div>
        <div class="kpi-unit">${c.unit}</div>
      </div>
    `).join("");
  };

  const renderBars = (containerId, rows, labelKey, valueKey, formatter = fmtNum, onSelect = null, selectedVal = null) => {
    const el = document.getElementById(containerId);
    if (!rows.length) {
      el.innerHTML = "<p class='metric-def'>No data available for this selection.</p>";
      return;
    }
    const maxVal = Math.max(...rows.map((r) => Number(r[valueKey]) || 0), 1);
    el.innerHTML = rows.map((r) => {
      const val = Number(r[valueKey]) || 0;
      const pct = Math.max(2, Math.round((val / maxVal) * 100));
      const isSelected = selectedVal && r[labelKey] === selectedVal ? " selected" : "";
      return `
        <div class="bar-row${isSelected}" data-key="${String(r[labelKey]).replace(/"/g, "&quot;")}">
          <div class="bar-header">
            <span>${r[labelKey]}</span>
            <strong>${formatter(val)}</strong>
          </div>
          <div class="bar-track"><div class="bar-fill" style="width:${pct}%"></div></div>
        </div>
      `;
    }).join("");

    if (onSelect) {
      el.querySelectorAll(".bar-row").forEach((rowEl) => {
        rowEl.addEventListener("click", () => onSelect(rowEl.dataset.key));
      });
    }
  };

  const renderTable = (containerId, columns, rows) => {
    const el = document.getElementById(containerId);
    if (!rows.length) {
      el.innerHTML = "<p class='metric-def'>No rows available.</p>";
      return;
    }
    const thead = columns.map((c) => `<th>${c.label}</th>`).join("");
    const tbody = rows.map((r) => `<tr>${columns.map((c) => `<td>${c.fmt ? c.fmt(r[c.key]) : r[c.key]}</td>`).join("")}</tr>`).join("");
    el.innerHTML = `<table><thead><tr>${thead}</tr></thead><tbody>${tbody}</tbody></table>`;
  };

  const renderSvgTrend = (containerId, rows, metric) => {
    const el = document.getElementById(containerId);
    if (!rows.length) {
      el.innerHTML = "<div class='empty-state'>No monthly data in selected period.</div>";
      return;
    }

    const w = 960;
    const h = 240;
    const pad = { top: 18, right: 20, bottom: 34, left: 64 };
    const plotW = w - pad.left - pad.right;
    const plotH = h - pad.top - pad.bottom;

    const getVal = (r) => {
      if (metric === "orders") return Number(r.order_count) || 0;
      if (metric === "late") return Number(r.late_delivery_rate_pct) || 0;
      return Number(r.gmv) || 0;
    };
    const fmtVal = (v) => {
      if (metric === "orders") return fmtNum(Math.round(v));
      if (metric === "late") return `${v.toFixed(1)}%`;
      return fmtBrl(v);
    };
    const fmtAxis = (v) => {
      if (metric === "late") return `${v.toFixed(0)}%`;
      if (v >= 1_000_000) return `${(v / 1_000_000).toFixed(1)}M`;
      if (v >= 1_000) return `${(v / 1_000).toFixed(0)}k`;
      return String(Math.round(v));
    };

    const vals = rows.map(getVal);
    const maxV = Math.max(...vals, 1);
    const stepX = rows.length > 1 ? plotW / (rows.length - 1) : plotW / 2;

    const pts = rows.map((r, i) => {
      const x = rows.length > 1 ? pad.left + i * stepX : pad.left + plotW / 2;
      const y = pad.top + plotH - (getVal(r) / maxV) * plotH;
      return { x, y, r };
    });

    const linePath = pts.map((p, i) => `${i === 0 ? "M" : "L"}${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(" ");
    const areaPath = `${linePath} L${pts[pts.length - 1].x.toFixed(1)},${(pad.top + plotH).toFixed(1)} L${pts[0].x.toFixed(1)},${(pad.top + plotH).toFixed(1)} Z`;

    const gridLines = [0, 0.25, 0.5, 0.75, 1].map((t) => {
      const y = pad.top + plotH - t * plotH;
      const label = fmtAxis(t * maxV);
      return `
        <line x1="${pad.left}" y1="${y.toFixed(1)}" x2="${w - pad.right}" y2="${y.toFixed(1)}" stroke="#e2e8f0" stroke-width="1" />
        <text x="${pad.left - 8}" y="${(y + 4).toFixed(1)}" text-anchor="end" font-size="11" fill="#475569">${label}</text>
      `;
    }).join("");

    const labelStep = Math.max(1, Math.ceil(rows.length / 8));
    const xLabels = pts.map((p, i) => {
      if (i % labelStep !== 0 && i !== pts.length - 1) return "";
      return `<text x="${p.x.toFixed(1)}" y="${h - 10}" text-anchor="middle" font-size="11" fill="#475569">${p.r.year_month}</text>`;
    }).join("");

    const dots = pts.map((p, i) => `
      <circle class="trend-dot" data-idx="${i}" cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="5" fill="#0f766e" stroke="#ffffff" stroke-width="2" style="cursor:pointer" />
    `).join("");

    el.innerHTML = `
      <svg class="svg-chart" viewBox="0 0 ${w} ${h}" role="img" aria-label="Monthly trend chart">
        ${gridLines}
        <path d="${areaPath}" fill="rgba(15, 118, 110, 0.14)" />
        <path d="${linePath}" fill="none" stroke="#0f766e" stroke-width="2.5" stroke-linejoin="round" />
        ${xLabels}
        ${dots}
      </svg>
      <div class="chart-tooltip" id="${containerId}-tip"></div>
    `;

    const tip = document.getElementById(`${containerId}-tip`);
    const showPoint = (idx) => {
      const row = rows[idx];
      tip.innerHTML = `
        <strong>${row.year_month}</strong> &bull;
        GMV: <strong>${fmtBrl(row.gmv)}</strong> &bull;
        Orders: <strong>${fmtNum(row.order_count)}</strong> &bull;
        AOV: <strong>${fmtBrl(row.aov)}</strong> &bull;
        Late: <strong>${row.late_delivery_rate_pct}%</strong>
      `;
    };
    showPoint(rows.length - 1);

    el.querySelectorAll(".trend-dot").forEach((dot) => {
      const handler = () => showPoint(Number(dot.dataset.idx));
      dot.addEventListener("mouseenter", handler);
      dot.addEventListener("click", handler);
    });
  };

  const renderCategoryDrilldown = (filteredCatRows) => {
    const titleEl = document.getElementById("drilldown-title");
    const subEl = document.getElementById("drilldown-subtitle");
    const clearBtn = document.getElementById("drilldown-clear");
    const bodyEl = document.getElementById("category-drilldown-body");

    if (!state.selectedCategory) {
      titleEl.textContent = "Category Drill-Down";
      subEl.textContent = "Select a category on the left to inspect its monthly trend and top sellers.";
      clearBtn.classList.add("hidden");
      bodyEl.innerHTML = "<div class='empty-state'>Tap any category bar to view item GMV trend, average item price, freight, and top 5 sellers.</div>";
      return;
    }

    const cat = state.selectedCategory;
    const rows = filteredCatRows
      .filter((r) => r.category === cat)
      .sort((a, b) => a.year_month.localeCompare(b.year_month));

    const totalItems = rows.reduce((s, r) => s + Number(r.items_sold), 0);
    const totalGmv = rows.reduce((s, r) => s + Number(r.item_gmv), 0);
    const totalFreight = rows.reduce((s, r) => s + Number(r.freight_value), 0);
    const avgPrice = totalItems ? totalGmv / totalItems : 0;

    titleEl.textContent = `Category: ${cat}`;
    subEl.textContent = `Period ${state.startMonth} to ${state.endMonth}`;
    clearBtn.classList.remove("hidden");

    const topSellers = (data.category_top_sellers || []).filter((s) => s.category === cat);
    const monthlyHtml = rows.map((r) => ({
      year_month: r.year_month,
      gmv: r.item_gmv,
      order_count: r.order_count,
      aov: r.order_count ? r.item_gmv / r.order_count : 0,
      late_delivery_rate_pct: 0,
    }));

    bodyEl.innerHTML = `
      <div class="kpi-grid">
        <div class="kpi-card"><div class="kpi-label">Items Sold</div><div class="kpi-value">${fmtNum(totalItems)}</div><div class="kpi-unit">In selected period</div></div>
        <div class="kpi-card"><div class="kpi-label">Item GMV</div><div class="kpi-value">${fmtBrl(totalGmv)}</div><div class="kpi-unit">Excl. freight</div></div>
        <div class="kpi-card"><div class="kpi-label">Avg Item Price</div><div class="kpi-value">${fmtBrl(avgPrice)}</div><div class="kpi-unit">GMV / items sold</div></div>
        <div class="kpi-card"><div class="kpi-label">Total Freight</div><div class="kpi-value">${fmtBrl(totalFreight)}</div><div class="kpi-unit">Shipping charges</div></div>
      </div>
      <div id="drilldown-svg" class="svg-chart-wrap" style="margin-bottom:1rem;"></div>
      <h3 style="margin:0 0 0.5rem;font-size:0.9rem;">Top 5 Sellers in ${cat} (Full Dataset)</h3>
      <div id="drilldown-sellers" class="table-wrap"></div>
    `;

    renderSvgTrend("drilldown-svg", monthlyHtml, "gmv");
    renderTable("drilldown-sellers", [
      { key: "seller_id", label: "Seller", fmt: (v) => `<span title="${v}">${String(v).slice(0, 10)}…${String(v).slice(-4)}</span>` },
      { key: "seller_city", label: "City" },
      { key: "seller_state", label: "State" },
      { key: "items_sold", label: "Items", fmt: fmtNum },
      { key: "item_gmv", label: "GMV", fmt: fmtBrl },
    ], topSellers);
  };

  const renderFilteredViews = () => {
    const inPeriod = (ym) => (!state.startMonth || ym >= state.startMonth) && (!state.endMonth || ym <= state.endMonth);
    filterSummary.textContent = `Period: ${state.startMonth} to ${state.endMonth}`;

    const monthly = (data.monthly_trend || []).filter((r) => inPeriod(r.year_month));
    const totalOrders = monthly.reduce((s, r) => s + Number(r.order_count), 0);
    const deliveredOrders = monthly.reduce((s, r) => s + Number(r.delivered_order_count), 0);
    const totalGmv = monthly.reduce((s, r) => s + Number(r.gmv), 0);
    const totalPay = monthly.reduce((s, r) => s + Number(r.order_payment_value), 0);
    const aov = totalOrders ? totalGmv / totalOrders : 0;

    renderKpis("kpi-overview", [
      { label: "Total GMV (Items)", value: fmtBrl(totalGmv), unit: "Excl. freight" },
      { label: "Total Payment Value", value: fmtBrl(totalPay), unit: "All payment methods" },
      { label: "Total Orders", value: fmtNum(totalOrders), unit: "Selected period" },
      { label: "Delivered Orders", value: fmtNum(deliveredOrders), unit: "Status = delivered" },
      { label: "AOV", value: fmtBrl(aov), unit: "Avg item GMV / order" },
    ]);

    renderSvgTrend("chart-monthly-trend", monthly, state.trendMetric);

    const statusMap = new Map();
    (data.monthly_status_metrics || [])
      .filter((r) => inPeriod(r.year_month))
      .forEach((r) => statusMap.set(r.order_status, (statusMap.get(r.order_status) || 0) + Number(r.order_count)));
    const statusRows = Array.from(statusMap.entries())
      .map(([order_status, order_count]) => ({ order_status, order_count }))
      .sort((a, b) => b.order_count - a.order_count);
    renderBars("chart-order-status", statusRows, "order_status", "order_count", fmtNum);

    const filteredCatRows = (data.monthly_category_metrics || []).filter((r) => inPeriod(r.year_month));
    const catMap = new Map();
    filteredCatRows.forEach((r) => catMap.set(r.category, (catMap.get(r.category) || 0) + Number(r.item_gmv)));
    const catRows = Array.from(catMap.entries())
      .map(([category, item_gmv]) => ({ category, item_gmv }))
      .sort((a, b) => b.item_gmv - a.item_gmv)
      .slice(0, 15);

    if (state.selectedCategory && !catMap.has(state.selectedCategory)) {
      state.selectedCategory = null;
    }

    renderBars(
      "chart-categories",
      catRows,
      "category",
      "item_gmv",
      fmtBrl,
      (cat) => {
        state.selectedCategory = state.selectedCategory === cat ? null : cat;
        renderFilteredViews();
      },
      state.selectedCategory,
    );
    renderCategoryDrilldown(filteredCatRows);
  };

  // Static full-dataset panels
  const k = data.kpis;
  renderBars("chart-payments", data.payments, "payment_type", "total_payment_value", fmtBrl);
  renderTable("table-sellers", [
    { key: "seller_id", label: "Seller" },
    { key: "seller_city", label: "City" },
    { key: "seller_state", label: "State" },
    { key: "items_sold", label: "Items", fmt: fmtNum },
    { key: "item_gmv", label: "GMV", fmt: fmtBrl },
  ], data.sellers);

  renderBars("chart-geo-orders", data.geography, "customer_state", "order_count", fmtNum);
  renderTable("table-geography", [
    { key: "customer_state", label: "State" },
    { key: "order_count", label: "Orders", fmt: fmtNum },
    { key: "unique_customer_count", label: "Unique Buyers", fmt: fmtNum },
    { key: "repeat_customer_count", label: "Repeat Buyers", fmt: fmtNum },
    { key: "gmv", label: "GMV", fmt: fmtBrl },
  ], data.geography);

  renderKpis("kpi-delivery", [
    { label: "Avg Delivery Days", value: k.avg_delivery_days !== null ? `${k.avg_delivery_days} d` : "N/A", unit: "Purchase to customer" },
    { label: "Late Delivery Rate", value: k.late_delivery_rate !== null ? `${(k.late_delivery_rate * 100).toFixed(1)}%` : "N/A", unit: "Delivered after estimate" },
    { label: "Avg Review Score", value: k.avg_review_score !== null ? `${k.avg_review_score} / 5` : "N/A", unit: "Submitted reviews" },
  ]);
  renderBars("chart-reviews", data.reviews, "review_score", "review_count", fmtNum);
  renderTable("table-delivery-geo", [
    { key: "customer_state", label: "State" },
    { key: "order_count", label: "Orders", fmt: fmtNum },
    { key: "average_delivery_days", label: "Avg Days" },
    { key: "late_delivery_rate_pct", label: "Late %", fmt: (v) => `${v}%` },
  ], data.geography);

  // Event listeners
  startSel.addEventListener("change", () => {
    if (startSel.value > endSel.value) endSel.value = startSel.value;
    state.startMonth = startSel.value;
    state.endMonth = endSel.value;
    renderFilteredViews();
  });

  endSel.addEventListener("change", () => {
    if (endSel.value < startSel.value) startSel.value = endSel.value;
    state.startMonth = startSel.value;
    state.endMonth = endSel.value;
    renderFilteredViews();
  });

  resetBtn.addEventListener("click", () => {
    if (months.length) {
      startSel.value = months[0];
      endSel.value = months[months.length - 1];
      state.startMonth = startSel.value;
      state.endMonth = endSel.value;
    }
    state.selectedCategory = null;
    renderFilteredViews();
  });

  document.getElementById("drilldown-clear").addEventListener("click", () => {
    state.selectedCategory = null;
    renderFilteredViews();
  });

  document.querySelectorAll(".toggle-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".toggle-btn").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      state.trendMetric = btn.dataset.trend;
      renderFilteredViews();
    });
  });

  document.querySelectorAll(".tab").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".tab").forEach((b) => {
        b.classList.remove("active");
        b.setAttribute("aria-selected", "false");
      });
      document.querySelectorAll(".page").forEach((p) => p.classList.remove("active"));
      btn.classList.add("active");
      btn.setAttribute("aria-selected", "true");
      document.getElementById(`page-${btn.dataset.page}`).classList.add("active");
    });
  });

  renderFilteredViews();
}

initDashboard();
