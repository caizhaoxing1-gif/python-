"use strict";

const pageSize = 10;
const sentimentLabels = { Positive: "正面", Neutral: "中立", Negative: "負面" };
const sentimentOrder = [
  { key: "Positive", label: "正面", color: "#198754", colorName: "綠色" },
  { key: "Neutral", label: "中立", color: "#6c757d", colorName: "灰色" },
  { key: "Negative", label: "負面", color: "#dc3545", colorName: "紅色" }
];
let newsItems = [];
let currentPage = 1;
let charts = {};

function showError(message) {
  const alert = document.getElementById("statusMessage");
  alert.textContent = message;
  alert.className = "alert alert-danger";
}

function drawChart(id, type, labels, values, label, colors = null, showLegend = true) {
  const canvas = document.getElementById(id);
  if (charts[id]) charts[id].destroy();
  charts[id] = new Chart(canvas, {
    type,
    data: {
      labels,
      datasets: [{
        label,
        data: values,
        backgroundColor: colors || undefined,
        borderColor: type === "line" ? "#2455a6" : (colors || undefined),
        borderWidth: 1
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: true,
      plugins: { legend: { display: showLegend } }
    }
  });
}

function renderSentimentLegend(counts) {
  const legend = document.getElementById("sentimentLegend");
  legend.replaceChildren();
  for (const item of sentimentOrder) {
    const entry = document.createElement("div");
    entry.className = "sentiment-legend-item";
    const swatch = document.createElement("span");
    swatch.className = "sentiment-swatch";
    swatch.style.backgroundColor = item.color;
    swatch.setAttribute("aria-hidden", "true");
    const label = document.createElement("span");
    label.textContent = item.colorName + "：" + item.label + "（" +
      (counts[item.key] || 0) + " 則）";
    entry.append(swatch, label);
    legend.appendChild(entry);
  }
}

function renderDashboard() {
  const sentiments = ["Positive", "Neutral", "Negative"];
  const sentimentCounts = Object.fromEntries(sentiments.map(value => [
    value,
    newsItems.filter(item => item.sentiment === value).length
  ]));
  document.getElementById("totalCount").textContent = newsItems.length;
  document.getElementById("positiveCount").textContent = sentimentCounts.Positive;
  document.getElementById("neutralCount").textContent = sentimentCounts.Neutral;
  document.getElementById("negativeCount").textContent = sentimentCounts.Negative;
  renderSentimentLegend(sentimentCounts);

  const byDay = new Map();
  const byCategory = new Map();
  for (const item of newsItems) {
    byDay.set(item.publish_time, (byDay.get(item.publish_time) || 0) + 1);
    byCategory.set(item.category, (byCategory.get(item.category) || 0) + 1);
  }
  const days = [...byDay.keys()].sort();
  const completeDays = [];
  if (days.length) {
    const day = new Date(days[0] + "T00:00:00Z");
    const lastDay = new Date(days[days.length - 1] + "T00:00:00Z");
    while (day <= lastDay) {
      const key = day.toISOString().slice(0, 10);
      completeDays.push(key);
      if (!byDay.has(key)) byDay.set(key, 0);
      day.setUTCDate(day.getUTCDate() + 1);
    }
  }
  drawChart("trendChart", "line", completeDays,
    completeDays.map(day => byDay.get(day)), "示範新聞數量");
  drawChart("sentimentChart", "doughnut",
    sentimentOrder.map(item => item.label),
    sentimentOrder.map(item => sentimentCounts[item.key]),
    "示範新聞數量",
    sentimentOrder.map(item => item.color),
    false
  );
  const categories = [...byCategory.keys()].sort();
  drawChart("categoryChart", "bar", categories, categories.map(category => byCategory.get(category)), "示範新聞數量");

  const keywordCounts = new Map();
  for (const item of newsItems) {
    for (const word of item.category === "科技" ? ["科技", "研究"] : [item.category]) {
      keywordCounts.set(word, (keywordCounts.get(word) || 0) + 1);
    }
  }
  const keywordList = document.getElementById("keywordList");
  keywordList.replaceChildren();
  for (const [word, count] of [...keywordCounts].sort((a, b) => b[1] - a[1]).slice(0, 20)) {
    const chip = document.createElement("span");
    chip.className = "keyword-chip";
    chip.textContent = `${word} (${count})`;
    keywordList.appendChild(chip);
  }
}

function getFilteredItems() {
  const form = document.getElementById("searchForm");
  const values = new FormData(form);
  const keyword = String(values.get("keyword") || "").trim().toLocaleLowerCase();
  const category = String(values.get("category") || "");
  const sentiment = String(values.get("sentiment") || "");
  const startDate = String(values.get("start_date") || "");
  const endDate = String(values.get("end_date") || "");
  return newsItems.filter(item => {
    const matchesText = !keyword || [item.title, item.summary, item.source]
      .some(value => value.toLocaleLowerCase().includes(keyword));
    return matchesText
      && (!category || item.category === category)
      && (!sentiment || item.sentiment === sentiment)
      && (!startDate || item.publish_time >= startDate)
      && (!endDate || item.publish_time <= endDate);
  });
}

function renderNews() {
  const items = getFilteredItems();
  const pageCount = Math.max(1, Math.ceil(items.length / pageSize));
  currentPage = Math.min(currentPage, pageCount);
  const visibleItems = items.slice((currentPage - 1) * pageSize, currentPage * pageSize);
  const table = document.getElementById("newsTable");
  table.replaceChildren();
  if (visibleItems.length === 0) {
    const row = table.insertRow();
    const cell = row.insertCell();
    cell.colSpan = 5;
    cell.className = "text-center text-secondary";
    cell.textContent = "沒有符合條件的示範資料";
  }
  for (const item of visibleItems) {
    const row = table.insertRow();
    for (const value of [
      item.title,
      item.category,
      sentimentLabels[item.sentiment] || item.sentiment,
      item.source,
      item.publish_time
    ]) {
      row.insertCell().textContent = value;
    }
  }
  document.getElementById("resultCount").textContent = `共 ${items.length} 筆`;
  document.getElementById("pageInfo").textContent = `第 ${currentPage} / ${pageCount} 頁`;
  document.getElementById("prevPage").disabled = currentPage <= 1;
  document.getElementById("nextPage").disabled = currentPage >= pageCount;
}

document.addEventListener("DOMContentLoaded", async () => {
  document.getElementById("searchForm").addEventListener("submit", event => {
    event.preventDefault();
    currentPage = 1;
    renderNews();
  });
  document.getElementById("searchForm").addEventListener("reset", () => {
    currentPage = 1;
    setTimeout(renderNews, 0);
  });
  document.getElementById("prevPage").addEventListener("click", () => {
    if (currentPage > 1) {
      currentPage--;
      renderNews();
    }
  });
  document.getElementById("nextPage").addEventListener("click", () => {
    currentPage++;
    renderNews();
  });

  try {
    const response = await fetch("./news.json", { headers: { Accept: "application/json" } });
    if (!response.ok) throw new Error(`示範資料載入失敗（HTTP ${response.status}）`);
    const data = await response.json();
    if (!Array.isArray(data)) throw new Error("示範資料格式錯誤");
    newsItems = data;
    renderDashboard();
    renderNews();
  } catch (error) {
    showError(error.message);
  }
});
