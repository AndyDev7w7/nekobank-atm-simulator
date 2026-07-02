const state = {
  token: localStorage.getItem("nekobank_token"),
  account: null,
  transactions: [],
  lastReceipt: null,
};

const loginView = document.querySelector("#login-view");
const appView = document.querySelector("#app-view");
const loginForm = document.querySelector("#login-form");
const loginAlert = document.querySelector("#login-alert");
const globalAlert = document.querySelector("#global-alert");
const viewPanels = document.querySelectorAll(".view-panel");
const navButtons = document.querySelectorAll("[data-view]");

const moneyFormatter = new Intl.NumberFormat("es-CO", {
  style: "currency",
  currency: "COP",
  maximumFractionDigits: 0,
});

const typeLabels = {
  deposit: "Deposito",
  withdrawal: "Retiro",
  transfer_out: "Transferencia enviada",
  transfer_in: "Transferencia recibida",
};

function formatMoney(value) {
  return moneyFormatter.format(Number(value || 0));
}

function formatDate(value) {
  if (!value) return "--";
  const normalized = value.includes("T") ? value : `${value.replace(" ", "T")}Z`;
  return new Intl.DateTimeFormat("es-CO", {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(new Date(normalized));
}

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function setAlert(element, message, type = "error") {
  element.textContent = message;
  element.className = `alert ${type}`;
  element.classList.toggle("hidden", !message);
}

function clearAlerts() {
  setAlert(loginAlert, "", "error");
  setAlert(globalAlert, "", "error");
}

async function api(path, options = {}) {
  const headers = {
    "Content-Type": "application/json",
    ...(options.headers || {}),
  };
  if (state.token) headers.Authorization = `Bearer ${state.token}`;

  const response = await fetch(path, {
    ...options,
    headers,
  });

  let payload = null;
  const text = await response.text();
  if (text) {
    try {
      payload = JSON.parse(text);
    } catch {
      payload = { detail: text };
    }
  }

  if (!response.ok) {
    const detail = Array.isArray(payload?.detail)
      ? payload.detail.map((item) => item.msg).join(" ")
      : payload?.detail || "No se pudo completar la operacion.";
    const error = new Error(detail);
    error.status = response.status;
    throw error;
  }

  return payload;
}

function showLogin() {
  appView.classList.add("hidden");
  loginView.classList.remove("hidden");
}

function showApp() {
  loginView.classList.add("hidden");
  appView.classList.remove("hidden");
}

function showView(name) {
  viewPanels.forEach((panel) => panel.classList.toggle("active", panel.id === `${name}-panel`));
  document
    .querySelectorAll(".nav-button")
    .forEach((button) => button.classList.toggle("active", button.dataset.view === name));
}

function renderAccount() {
  if (!state.account) return;
  const account = state.account;
  document.querySelector("#sidebar-account").textContent = account.account_number;
  document.querySelector("#welcome-name").textContent = `Hola, ${account.owner_name}`;
  document.querySelector("#dashboard-balance").textContent = formatMoney(account.balance);
  document.querySelector("#dashboard-account").textContent = account.account_number;
  document.querySelector("#dashboard-status").textContent = account.is_blocked ? "Bloqueada" : "Activa";
  document.querySelector("#balance-owner").textContent = `${account.owner_name} - ${account.account_number}`;
  document.querySelector("#balance-value").textContent = formatMoney(account.balance);
}

function renderRecentTransactions() {
  const container = document.querySelector("#recent-transactions");
  const recent = state.transactions.slice(0, 5);
  if (!recent.length) {
    container.className = "transaction-list empty-state";
    container.textContent = "Sin movimientos todavia.";
    return;
  }

  container.className = "transaction-list";
  container.innerHTML = recent
    .map(
      (item) => `
        <article class="transaction-item">
          <div>
            <strong>${escapeHtml(typeLabels[item.type] || item.type)}</strong>
            <span>${escapeHtml(item.description || "Movimiento registrado")} · ${formatDate(item.created_at)}</span>
          </div>
          <strong>${formatMoney(item.amount)}</strong>
        </article>
      `,
    )
    .join("");
}

function renderHistory() {
  const body = document.querySelector("#history-body");
  if (!state.transactions.length) {
    body.innerHTML = `
      <tr>
        <td colspan="6" class="empty-state">Sin movimientos registrados.</td>
      </tr>
    `;
    return;
  }

  body.innerHTML = state.transactions
    .map(
      (item) => `
        <tr>
          <td>${escapeHtml(typeLabels[item.type] || item.type)}</td>
          <td>${formatMoney(item.amount)}</td>
          <td>${formatMoney(item.previous_balance)}</td>
          <td>${formatMoney(item.new_balance)}</td>
          <td>${formatDate(item.created_at)}</td>
          <td>
            <button class="secondary-action receipt-link" data-receipt-id="${item.id}" type="button">
              Ver
            </button>
          </td>
        </tr>
      `,
    )
    .join("");
}

function renderReceipt(receipt) {
  const container = document.querySelector("#receipt-content");
  if (!receipt) {
    container.className = "receipt-content empty-state";
    container.textContent = "Aun no hay un recibo seleccionado.";
    return;
  }

  container.className = "receipt-content";
  container.innerHTML = `
    <div class="receipt-grid">
      <div class="receipt-field"><span>ID</span><strong>${receipt.transaction_id}</strong></div>
      <div class="receipt-field"><span>Tipo</span><strong>${escapeHtml(typeLabels[receipt.type] || receipt.type)}</strong></div>
      <div class="receipt-field"><span>Cuenta origen</span><strong>${escapeHtml(receipt.source_account || "No aplica")}</strong></div>
      <div class="receipt-field"><span>Cuenta destino</span><strong>${escapeHtml(receipt.destination_account || "No aplica")}</strong></div>
      <div class="receipt-field"><span>Monto</span><strong>${formatMoney(receipt.amount)}</strong></div>
      <div class="receipt-field"><span>Saldo anterior</span><strong>${formatMoney(receipt.previous_balance)}</strong></div>
      <div class="receipt-field"><span>Saldo nuevo</span><strong>${formatMoney(receipt.new_balance)}</strong></div>
      <div class="receipt-field"><span>Fecha</span><strong>${formatDate(receipt.created_at)}</strong></div>
      <div class="receipt-field"><span>Descripcion</span><strong>${escapeHtml(receipt.description || "Sin descripcion")}</strong></div>
      <div class="receipt-field"><span>Mensaje</span><strong>${escapeHtml(receipt.message)}</strong></div>
    </div>
  `;
}

function receiptAsText(receipt) {
  if (!receipt) return "NekoBank ATM - Sin recibo seleccionado.";
  return [
    "NekoBank ATM - Recibo",
    `ID: ${receipt.transaction_id}`,
    `Tipo: ${typeLabels[receipt.type] || receipt.type}`,
    `Cuenta origen: ${receipt.source_account || "No aplica"}`,
    `Cuenta destino: ${receipt.destination_account || "No aplica"}`,
    `Monto: ${formatMoney(receipt.amount)}`,
    `Saldo anterior: ${formatMoney(receipt.previous_balance)}`,
    `Saldo nuevo: ${formatMoney(receipt.new_balance)}`,
    `Fecha: ${formatDate(receipt.created_at)}`,
    `Descripcion: ${receipt.description || "Sin descripcion"}`,
    `Mensaje: ${receipt.message}`,
  ].join("\n");
}

async function refreshAccount() {
  const payload = await api("/api/me");
  state.account = payload.account;
  renderAccount();
}

async function refreshTransactions() {
  const payload = await api("/api/transactions?limit=50");
  state.transactions = payload.transactions || [];
  renderRecentTransactions();
  renderHistory();
}

function parseAmount(form) {
  const amount = Number(form.elements.amount.value);
  if (!Number.isInteger(amount) || amount <= 0) {
    throw new Error("El monto debe ser un numero entero mayor que cero.");
  }
  return amount;
}

function operationPayload(form) {
  return {
    amount: parseAmount(form),
    description: form.elements.description?.value.trim() || null,
  };
}

async function handleOperation(form, path, extra = {}) {
  clearAlerts();
  const payload = { ...operationPayload(form), ...extra };
  const result = await api(path, {
    method: "POST",
    body: JSON.stringify(payload),
  });

  state.account = result.account;
  state.lastReceipt = result.receipt;
  renderAccount();
  renderReceipt(state.lastReceipt);
  await refreshTransactions();
  setAlert(globalAlert, result.message || "Operacion completada.", "success");
  showView("receipt");
  form.reset();
}

loginForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  clearAlerts();
  const form = event.currentTarget;
  const accountNumber = form.elements.account_number.value.trim();
  const pin = form.elements.pin.value.trim();

  if (!accountNumber || !pin) {
    setAlert(loginAlert, "Escribe numero de cuenta y PIN.", "error");
    return;
  }

  try {
    const result = await api("/api/auth/login", {
      method: "POST",
      body: JSON.stringify({ account_number: accountNumber, pin }),
    });
    state.token = result.token;
    state.account = result.account;
    localStorage.setItem("nekobank_token", state.token);
    form.reset();
    showApp();
    renderAccount();
    await refreshTransactions();
    showView("dashboard");
  } catch (error) {
    const type = error.status === 423 ? "blocked" : "error";
    setAlert(loginAlert, error.message || "No se pudo iniciar sesion.", type);
  }
});

document.querySelector("#deposit-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  try {
    await handleOperation(event.currentTarget, "/api/deposit");
  } catch (error) {
    setAlert(globalAlert, error.message, "error");
  }
});

document.querySelector("#withdraw-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  try {
    await handleOperation(event.currentTarget, "/api/withdraw");
  } catch (error) {
    setAlert(globalAlert, error.message, "error");
  }
});

document.querySelector("#transfer-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const form = event.currentTarget;
  const target = form.elements.target_account_number.value.trim();
  if (!target) {
    setAlert(globalAlert, "Escribe una cuenta destino.", "error");
    return;
  }
  if (state.account && target === state.account.account_number) {
    setAlert(globalAlert, "No puedes transferirte a ti mismo.", "error");
    return;
  }

  try {
    await handleOperation(form, "/api/transfer", { target_account_number: target });
  } catch (error) {
    setAlert(globalAlert, error.message, "error");
  }
});

document.querySelector("#logout-button").addEventListener("click", async () => {
  try {
    if (state.token) {
      await api("/api/auth/logout", { method: "POST" });
    }
  } catch {
    // Local demo logout should still clear the browser session.
  } finally {
    localStorage.removeItem("nekobank_token");
    state.token = null;
    state.account = null;
    state.transactions = [];
    state.lastReceipt = null;
    renderReceipt(null);
    showLogin();
  }
});

document.querySelector("#refresh-balance").addEventListener("click", async () => {
  try {
    await refreshAccount();
    setAlert(globalAlert, "Saldo actualizado.", "success");
  } catch (error) {
    setAlert(globalAlert, error.message, "error");
  }
});

document.querySelector("#refresh-history").addEventListener("click", async () => {
  try {
    await refreshTransactions();
    setAlert(globalAlert, "Historial actualizado.", "success");
  } catch (error) {
    setAlert(globalAlert, error.message, "error");
  }
});

document.querySelector("#history-body").addEventListener("click", async (event) => {
  const button = event.target.closest(".receipt-link");
  if (!button) return;
  try {
    const payload = await api(`/api/receipt/${button.dataset.receiptId}`);
    state.lastReceipt = payload.receipt;
    renderReceipt(state.lastReceipt);
    showView("receipt");
  } catch (error) {
    setAlert(globalAlert, error.message, "error");
  }
});

document.querySelector("#print-receipt").addEventListener("click", () => {
  window.print();
});

document.querySelector("#download-receipt").addEventListener("click", () => {
  const blob = new Blob([receiptAsText(state.lastReceipt)], { type: "text/plain" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = state.lastReceipt
    ? `nekobank-receipt-${state.lastReceipt.transaction_id}.txt`
    : "nekobank-receipt.txt";
  link.click();
  URL.revokeObjectURL(url);
});

navButtons.forEach((button) => {
  button.addEventListener("click", () => {
    if (button.dataset.view) showView(button.dataset.view);
  });
});

async function boot() {
  if (!state.token) {
    showLogin();
    return;
  }

  try {
    showApp();
    await refreshAccount();
    await refreshTransactions();
    renderReceipt(null);
    showView("dashboard");
  } catch {
    localStorage.removeItem("nekobank_token");
    state.token = null;
    showLogin();
  }
}

boot();
