// Ledgerly's invoice editor. Product code: the harness must never edit it.
// All money is held in pence.

const CUSTOMERS = {
  acme: { name: "Acme Ltd", termsDays: 30 },
  bolt: { name: "Bolt & Co", termsDays: 14 },
};
const ISSUE_DATE = new Date(Date.UTC(2026, 11, 1));
const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const VAT_PERCENT = 20;

const invoice = { lines: [], discountPercent: 0, sent: false };
let nextNumber = 1;

const el = (id) => document.querySelector(`[data-testid="${id}"]`);
const money = (pence) => `£${(pence / 100).toFixed(2)}`;
const formatDate = (date) => `${date.getUTCDate()} ${MONTHS[date.getUTCMonth()]} ${date.getUTCFullYear()}`;

function percentOf(pence, percent) {
  return Math.round((pence * percent) / 100);
}

function totals() {
  const subtotal = invoice.lines.reduce((sum, line) => sum + line.quantity * line.unitPence, 0);
  const discount = percentOf(subtotal, invoice.discountPercent);
  const vat = percentOf(subtotal - discount, VAT_PERCENT);
  return { subtotal, discount, vat, total: subtotal - discount + vat };
}

function renderTotals() {
  const t = totals();
  el("subtotal").textContent = money(t.subtotal);
  el("discount").textContent = money(t.discount);
  el("vat").textContent = money(t.vat);
  el("invoice-total").textContent = money(t.total);
}

function renderLines() {
  const body = el("lines");
  body.replaceChildren();
  for (const line of invoice.lines) {
    const row = document.createElement("tr");
    for (const text of [line.description, String(line.quantity), money(line.unitPence), money(line.quantity * line.unitPence)]) {
      const cell = document.createElement("td");
      cell.textContent = text;
      row.append(cell);
    }
    const remove = document.createElement("button");
    remove.textContent = `Remove ${line.description}`;
    remove.disabled = invoice.sent;
    remove.addEventListener("click", () => {
      invoice.lines = invoice.lines.filter((l) => l !== line);
      render();
    });
    const cell = document.createElement("td");
    cell.append(remove);
    row.append(cell);
    body.append(row);
  }
}

function renderDueDate() {
  const customer = CUSTOMERS[el("customer").value];
  const due = new Date(ISSUE_DATE.getTime() + customer.termsDays * 86400000);
  el("due-date").textContent = formatDate(due);
}

function render() {
  renderLines();
  renderTotals();
  renderDueDate();
  el("send-invoice").disabled = invoice.sent || invoice.lines.length === 0;
  document.getElementById("add-line").disabled = invoice.sent;
}

document.getElementById("add-line").addEventListener("click", () => {
  const description = el("line-description").value.trim();
  const quantity = parseInt(el("line-quantity").value, 10);
  const unitPence = Math.round(parseFloat(el("line-price").value) * 100);
  if (!description || !(quantity >= 1) || !(unitPence >= 0)) return;

  invoice.lines.push({ description, quantity, unitPence });
  el("line-description").value = "";
  el("line-quantity").value = "1";
  el("line-price").value = "";
  render();
});

el("apply-discount").addEventListener("click", () => {
  const code = el("discount-code").value.trim().toUpperCase();
  if (code === "EARLY5") {
    invoice.discountPercent = 5;
    el("discount-message").textContent = "";
  } else {
    el("discount-message").textContent = "Unknown discount code";
  }
  render();
});

el("customer").addEventListener("change", render);

el("send-invoice").addEventListener("click", () => {
  const number = `INV-${String(nextNumber++).padStart(4, "0")}`;
  const customer = CUSTOMERS[el("customer").value];
  invoice.sent = true;
  el("confirmation").textContent = `Invoice ${number} sent to ${customer.name}`;
  el("confirmation").hidden = false;
  render();
});

render();
