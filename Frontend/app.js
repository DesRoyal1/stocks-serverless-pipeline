const API_URL = "https://1uoo5ypt30.execute-api.us-east-1.amazonaws.com/prod/movers";

const tableBody = document.querySelector("#moversTable tbody");
const loadingState = document.getElementById("loadingState");
const errorState = document.getElementById("errorState");
const emptyState = document.getElementById("emptyState");
const tableWrap = document.getElementById("tableWrap");
const refreshBtn = document.getElementById("refreshBtn");

const recordCount = document.getElementById("recordCount");
const latestWinner = document.getElementById("latestWinner");
const largestMove = document.getElementById("largestMove");

function formatCurrency(value) {
  return `$${Number(value).toFixed(2)}`;
}

function formatPercent(value) {
  const num = Number(value);
  return `${num > 0 ? "+" : ""}${num.toFixed(2)}%`;
}

function getDirectionBadge(value) {
  const num = Number(value);
  if (num >= 0) {
    return '<span class="badge badge-up">Up Day</span>';
  }
  return '<span class="badge badge-down">Down Day</span>';
}

function getChangeClass(value) {
  return Number(value) >= 0 ? "change-up" : "change-down";
}

function resetStates() {
  loadingState.classList.add("hidden");
  errorState.classList.add("hidden");
  emptyState.classList.add("hidden");
  tableWrap.classList.add("hidden");
}

function renderStats(data) {
  recordCount.textContent = data.length;

  if (data.length > 0) {
    latestWinner.textContent = data[0].symbol;
    const biggest = data.reduce((max, item) =>
      Math.abs(Number(item.percentChange)) > Math.abs(Number(max.percentChange)) ? item : max
    );
    largestMove.textContent = formatPercent(biggest.percentChange);
  } else {
    latestWinner.textContent = "--";
    largestMove.textContent = "--";
  }
}

function renderTable(data) {
  tableBody.innerHTML = "";

  data.forEach((stock) => {
    const row = document.createElement("tr");
    row.innerHTML = `
      <td>${stock.date}</td>
      <td><strong>${stock.symbol}</strong></td>
      <td class="${getChangeClass(stock.percentChange)}">${formatPercent(stock.percentChange)}</td>
      <td>${formatCurrency(stock.closingPrice)}</td>
      <td>${getDirectionBadge(stock.percentChange)}</td>
    `;
    tableBody.appendChild(row);
  });
}

async function loadMovers() {
  resetStates();
  loadingState.classList.remove("hidden");

  try {
    const response = await fetch(API_URL);

    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }

    const data = await response.json();

    loadingState.classList.add("hidden");
    renderStats(data);

    if (!Array.isArray(data) || data.length === 0) {
      emptyState.classList.remove("hidden");
      return;
    }

    renderTable(data);
    tableWrap.classList.remove("hidden");
  } catch (error) {
    console.error("Error loading movers:", error);
    loadingState.classList.add("hidden");
    errorState.classList.remove("hidden");
  }
}

refreshBtn.addEventListener("click", loadMovers);

loadMovers();