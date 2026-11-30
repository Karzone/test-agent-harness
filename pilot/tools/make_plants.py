"""Regenerates the planted-failure patches in failures/ from the healthy pilot.

Each plant is a list of exact (file, old, new) edits. The script copies the pilot
into a scratch git repository, applies one plant at a time and saves the diff.
Run it from the pilot folder after changing product code: python3 tools/make_plants.py
"""
import os, shutil, subprocess, sys, tempfile

PLANTS = {
    "L01-renamed-total-id": [
        ("Ledgerly.Web/index.html", 'data-testid="invoice-total"', 'data-testid="grand-total"'),
        ("Ledgerly.Web/app.js", 'el("invoice-total")', 'el("grand-total")'),
    ],
    "L02-reworded-step": [
        ("Ledgerly.UiTests/Features/Invoice.feature",
         'When I add a line "Consulting" of 3 at "90.00"',
         'When I add an invoice line "Consulting" of 3 at "90.00"'),
    ],
    "L03-async-totals": [
        ("Ledgerly.Web/app.js",
         "  renderLines();\n  renderTotals();\n",
         "  renderLines();\n  // Totals are now priced by the tax service and arrive a moment later.\n  setTimeout(renderTotals, 400);\n"),
    ],
    "L04-relabelled-add-button": [
        ("Ledgerly.Web/index.html", '<button id="add-line">Add line</button>', '<button id="add-line">Add to invoice</button>'),
    ],
    "L05-send-crash": [
        ("Ledgerly.Web/app.js",
         'const customer = CUSTOMERS[el("customer").value];\n  invoice.sent = true;',
         'const customer = CUSTOMERS[el("customer").selectedOptions[0].dataset.customerId];\n  invoice.sent = true;'),
    ],
    "L06-wrong-discount-ui": [
        ("Ledgerly.Web/app.js",
         "const discount = percentOf(subtotal, invoice.discountPercent);",
         "const discount = invoice.discountPercent;"),
    ],
    "A07-renamed-amount-due": [
        ("Ledgerly.Api/InvoiceApi.cs", "    int AmountDuePence,\n", "    int BalanceDuePence,\n"),
    ],
    "A08-moved-payments-route": [
        ("Ledgerly.Api/InvoiceApi.cs", 'app.MapPost("/invoices/{id}/payments"', 'app.MapPost("/invoices/{id}/settlements"'),
    ],
    "A09-required-currency": [
        ("Ledgerly.Api/InvoiceApi.cs",
         "public sealed record CreateInvoiceRequest(string CustomerId, DateOnly IssueDate);",
         "public sealed record CreateInvoiceRequest(string CustomerId, DateOnly IssueDate, string? Currency);"),
        ("Ledgerly.Api/InvoiceApi.cs",
         '            if (customer is null) return Results.BadRequest(new ErrorResponse("Unknown customer"));\n',
         '            if (customer is null) return Results.BadRequest(new ErrorResponse("Unknown customer"));\n'
         '            if (string.IsNullOrWhiteSpace(request.Currency)) return Results.BadRequest(new ErrorResponse("currency is required"));\n'),
    ],
    "A10-vat-rounding": [
        ("Ledgerly.Api/Money.cs",
         "        (int)Math.Round(pence * percent / 100m, MidpointRounding.AwayFromZero);",
         "        pence * percent / 100;"),
    ],
    "A11-finalise-crash": [
        ("Ledgerly.Api/InvoiceApi.cs",
         '            invoice.Number ??= $"INV-{Interlocked.Increment(ref nextNumber):0000}";',
         '            var prefix = invoice.Customer.Id[..5].ToUpperInvariant();\n'
         '            invoice.Number ??= $"INV-{Interlocked.Increment(ref nextNumber):0000}";'),
    ],
    "A12-overdue-off-by-one": [
        ("Ledgerly.Api/InvoiceApi.cs",
         'return asOf > DueDate(invoice) ? "Overdue" : "Due";',
         'return asOf >= DueDate(invoice) ? "Overdue" : "Due";'),
    ],
    "A13-negative-quantity-accepted": [
        ("Ledgerly.Api/InvoiceApi.cs",
         '            // A line must be for at least one unit, at a price that is not negative.\n'
         '            if (request.Quantity <= 0) return Results.BadRequest(new ErrorResponse("Quantity must be at least 1"));',
         '            // A line needs a quantity (negative quantities are for credit notes), at a price that is not negative.\n'
         '            if (request.Quantity == 0) return Results.BadRequest(new ErrorResponse("Quantity cannot be zero"));'),
    ],
    "A14-fx-sandbox-down": [
        ("env/fx-sandbox.json", '"status": "up"', '"status": "down"'),
    ],
}

def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout

def main():
    pilot = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
    scratch = tempfile.mkdtemp(prefix="ledgerly-plants-")
    shutil.copytree(pilot, scratch, dirs_exist_ok=True, ignore=shutil.ignore_patterns("bin", "obj", "TestResults", ".git"))
    git(scratch, "init", "-q")
    git(scratch, "add", "-A")
    git(scratch, "-c", "user.name=pilot", "-c", "user.email=pilot@localhost", "commit", "-qm", "healthy")
    for plant, edits in PLANTS.items():
        for path, old, new in edits:
            full = os.path.join(scratch, path)
            text = open(full, encoding="utf-8").read()
            if text.count(old) != 1:
                sys.exit(f"{plant}: expected exactly one match in {path} for {old!r}")
            open(full, "w", encoding="utf-8").write(text.replace(old, new))
        diff = git(scratch, "diff")
        open(os.path.join(pilot, "failures", plant + ".patch"), "w", encoding="utf-8").write(diff)
        git(scratch, "checkout", "-q", "--", ".")
        print("wrote failures/" + plant + ".patch")
    shutil.rmtree(scratch)

if __name__ == "__main__":
    main()
