async function initDashboard() {
  const res = await fetch("./data/dashboard_data.json");
  const data = await res.json();

  document.getElementById("meta-badge").textContent =
    `Refreshed: ${data.metadata.generated_at} | Window: ${data.metadata.date_range.min_order_timestamp || "N/A"} to ${data.metadata.date_range.max_order_timestamp || "N/A"}`;
  document.getElementById("disclaimer").textContent = data.metadata.source_disclaimer;

  const fmtNum = (n) => (n === null || n === undefined ? "N/A" : Number(n).toLocaleString("en-US"));
  const fmtBrl = (n) => (n === null || n === undefined ? "N/A" : `BRL ${Number(n).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`);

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

  const renderBars = (containerId, rows, labelKey, valueKey, formatter = fmtNum) => {
    const el = document.getElementById(containerId);
    if (!rows.length) {
      el.innerHTML = "<p class='metric-def'>No data available.</p>";
      return;
    }
    const maxVal = Math.max(...rows.map((r) => Number(r[valueKey]) || 0), 1);
    el.innerHTML = rows.map((r) => {
      const val = Number(r[valueKey]) || 0;
      const pct = Math.max(2, Math.round((val / maxVal) * 100));
      return `
        <div class="bar-row">
          <div class="bar-header">
            <span>${r[labelKey]}</span>
            <strong>${formatter(val)}</strong>
          </div>
          <div class="bar-track"><div class="bar-fill" style="width:${pct}%"></div></div>
        </div>
      `;
    }).join("");
  };

  const renderTable = (containerId, columns, rows) => {
    const el = document.getElementById(containerId);
    const thead = columns.map((c) => `<th>${c.label}</th>`).join("");
    const tbody = rows.map((r) => `<tr>${columns.map((c) => `<td>${c.fmt ? c.fmt(r[c.key]) : r[c.key]}</td>`).join("")}</tr>`).join("");
    el.innerHTML = `<table><thead><tr>${thead}</tr></thead><tbody>${tbody}</tbody></table>`;
  };

  const k = data.kpis;
  renderKpis("kpi-overview", [
    { label: "Total GMV (Items)", value: fmtBrl(k.total_gmv), unit: "Excl. freight" },
    { label: "Total Payment Value", value: fmtBrl(k.total_payment_value), unit: "All payment methods" },
    { label: "Total Orders", value: fmtNum(k.total_orders), unit: "All statuses" },
    { label: "Delivered Orders", value: fmtNum(k.delivered_orders), unit: "Status = delivered" },
    { label: "AOV", value: fmtBrl(k.aov), unit: "Avg item GMV / order" },
  ]);

  renderBars("chart-monthly-gmv", data.monthly_trend, "year_month", "gmv", fmtBrl);
  renderBars("chart-order-status", data.order_status, "order_status", "order_count", fmtNum);
  renderBars("chart-payments", data.payments, "payment_type", "total_payment_value", fmtBrl);

  renderBars("chart-categories", data.categories, "category", "item_gmv", fmtBrl);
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
}

initDashboard();
