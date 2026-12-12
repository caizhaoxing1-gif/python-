
"use strict";

const state = { page: 1, pages: 1, charts: {} };
const SENTIMENT_ORDER = [
  { key: "Positive", label: "正面", color: "#198754", colorName: "綠色" },
  { key: "Neutral", label: "中立", color: "#6c757d", colorName: "灰色" },
  { key: "Negative", label: "負面", color: "#dc3545", colorName: "紅色" }
];

async function apiGet(url) {
  const response = await fetch(url, {
    headers: { "Accept": "application/json" }
  });
  const data = await response.json().catch(() => null);
  if (!response.ok) {
    throw new Error(data?.error || ("API 錯誤：" + response.status));
  }
  return data;
}

async function apiPost(url) {
  const response = await fetch(url, {
    method: "POST",
    headers: { "Accept": "application/json" }
  });
  const data = await response.json().catch(() => null);
  if (!response.ok) {
    throw new Error(data?.error || ("API 錯誤：" + response.status));
  }
  return data;
}

function formatTaiwanDate(value) {
  if (!value) return "—";

  // API timestamps are UTC. Keep compatibility with older responses that omit
  // an explicit timezone suffix.
  const normalized = /(?:Z|[+-]\d{2}:\d{2})$/i.test(value)
    ? value
    : value + "Z";
  const date = new Date(normalized);
  if (Number.isNaN(date.getTime())) return "—";

  const parts = new Intl.DateTimeFormat("en", {
    timeZone: "Asia/Taipei",
    year: "numeric",
    month: "2-digit",
    day: "2-digit"
  }).formatToParts(date);
  const fields = Object.fromEntries(parts.map(part => [part.type, part.value]));
  return fields.year + "-" + fields.month + "-" + fields.day;
}

function showMessage(message, type = "info") {
  const el = document.getElementById("statusMessage");
  el.textContent = message;
  el.className = `alert alert-${type}`;
}

function hideMessage() {
  const el = document.getElementById("statusMessage");
  el.className = "alert d-none";
}

function makeChart(id, type, labels, values, label, colors = null, showLegend = true) {
  const canvas = document.getElementById(id);
  if (!canvas) return;

  if (state.charts[id]) state.charts[id].destroy();

  state.charts[id] = new Chart(canvas, {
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
      plugins: {
        legend: { display: showLegend }
      }
    }
  });
}

function renderSentimentLegend(counts) {
  const legend = document.getElementById("sentimentLegend");
  legend.replaceChildren();

  SENTIMENT_ORDER.forEach(item => {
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
  });
}

async function loadDashboard() {
  const data = await apiGet("/api/dashboard");

  const trend = data.trend || [];
  const trendEmpty = document.getElementById("trendEmpty");
  trendEmpty.classList.toggle("d-none", trend.length > 0);
  if (!trend.length) {
    trendEmpty.textContent = data.total_count
      ? "已收錄新聞缺少有效日期，無法繪製趨勢。"
      : "目前尚無已收錄新聞；按「更新新聞」匯入資料後即可查看趨勢。";
  }

  document.getElementById("todayCount").textContent = data.today_count ?? 0;
  document.getElementById("totalCount").textContent = data.total_count ?? 0;

  const sentimentMap = Object.fromEntries(
    (data.sentiments || []).map(x => [x.sentiment, x.count])
  );
  renderSentimentLegend(sentimentMap);

  document.getElementById("positiveCount").textContent =
    sentimentMap.Positive || 0;
  document.getElementById("neutralCount").textContent =
    sentimentMap.Neutral || 0;
  document.getElementById("negativeCount").textContent =
    sentimentMap.Negative || 0;

  makeChart(
    "trendChart",
    "line",
    (data.trend || []).map(x => x.date),
    (data.trend || []).map(x => x.count),
    "新聞數量"
  );

  makeChart(
    "sentimentChart",
    "doughnut",
    SENTIMENT_ORDER.map(x => x.label),
    SENTIMENT_ORDER.map(x => sentimentMap[x.key] || 0),
    "新聞數量",
    SENTIMENT_ORDER.map(x => x.color),
    false
  );

  makeChart(
    "categoryChart",
    "bar",
    (data.categories || []).map(x => x.category),
    (data.categories || []).map(x => x.count),
    "新聞數量"
  );

  const keywordList = document.getElementById("keywordList");
  keywordList.replaceChildren();

  (data.keywords || []).forEach(item => {
    const span = document.createElement("span");
    span.className = "keyword-chip";
    span.textContent = `${item.word} (${item.count})`;
    keywordList.appendChild(span);
  });

  if (!data.keywords?.length) {
    keywordList.textContent = "尚無關鍵字資料";
  }
}

function getSearchParams() {
  const form = document.getElementById("searchForm");
  const params = new URLSearchParams(new FormData(form));

  params.set("page", String(state.page));
  params.set("per_page", "10");

  for (const [key, value] of [...params.entries()]) {
    if (!value) params.delete(key);
  }

  return params;
}

async function loadNews() {
  const data = await apiGet(
    `/api/search?${getSearchParams().toString()}`
  );

  const tbody = document.getElementById("newsTable");
  tbody.replaceChildren();

  if (!data.items.length) {
    const tr = document.createElement("tr");
    const td = document.createElement("td");

    td.colSpan = 5;
    td.className = "text-center text-secondary";
    td.textContent = "沒有符合條件的新聞";

    tr.appendChild(td);
    tbody.appendChild(tr);
  }

  data.items.forEach(item => {
    const tr = document.createElement("tr");
    const titleCell = document.createElement("td");
    const link = document.createElement("a");

    link.className = "news-title-link";
    link.href = `/news/${encodeURIComponent(item.id)}`;
    link.textContent = item.title;

    titleCell.appendChild(link);

    [
      titleCell,
      item.category,
      SENTIMENT_ORDER.find(x => x.key === item.sentiment)?.label || item.sentiment,
      item.source,
      formatTaiwanDate(item.publish_time || item.created_at)
    ].forEach(value => {
      if (value instanceof Node) {
        tr.appendChild(value);
      } else {
        const td = document.createElement("td");
        td.textContent = value ?? "";
        tr.appendChild(td);
      }
    });

    tbody.appendChild(tr);
  });

  state.pages = data.pages || 1;

  document.getElementById("resultCount").textContent =
    `共 ${data.total} 筆`;

  document.getElementById("pageInfo").textContent =
    `第 ${data.page} / ${state.pages} 頁`;

  document.getElementById("prevPage").disabled = state.page <= 1;
  document.getElementById("nextPage").disabled = state.page >= state.pages;
}

async function refreshAll() {
  hideMessage();
  const results = await Promise.allSettled([loadDashboard(), loadNews()]);
  const failure = results.find(result => result.status === "rejected");
  if (failure) {
    showMessage(failure.reason?.message || "資料載入失敗。", "danger");
  }
}

document.addEventListener("DOMContentLoaded", () => {
  refreshAll();

  document.getElementById("searchForm").addEventListener(
    "submit",
    event => {
      event.preventDefault();
      state.page = 1;
      loadNews().catch(e => showMessage(e.message, "danger"));
    }
  );

  document.getElementById("searchForm").addEventListener(
    "reset",
    () => {
      setTimeout(() => {
        state.page = 1;
        loadNews().catch(e => showMessage(e.message, "danger"));
      }, 0);
    }
  );

  document.getElementById("prevPage").addEventListener("click", () => {
    if (state.page > 1) {
      state.page--;
      loadNews().catch(e => showMessage(e.message, "danger"));
    }
  });

  document.getElementById("nextPage").addEventListener("click", () => {
    if (state.page < state.pages) {
      state.page++;
      loadNews().catch(e => showMessage(e.message, "danger"));
    }
  });

  document.getElementById("crawlButton").addEventListener(
    "click",
    async event => {
      const button = event.currentTarget;

      button.disabled = true;
      button.textContent = "更新中…";

      try {
        const result = await apiPost("/api/crawl");

        showMessage(
          `${result.message}：取得 ${result.fetched} 筆，新增 ${result.added} 筆。`,
          "success"
        );

        await Promise.all([loadDashboard(), loadNews()]);
      } catch (error) {
        showMessage(error.message, "danger");
      } finally {
        button.disabled = false;
        button.textContent = "更新新聞";
      }
    }
  );
});
