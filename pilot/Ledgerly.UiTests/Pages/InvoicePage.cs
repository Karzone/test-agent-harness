using Microsoft.Playwright;

namespace Ledgerly.UiTests.Pages;

/// <summary>Page object for Ledgerly's invoice editor.</summary>
public sealed class InvoicePage(IPage page)
{
    // ── Customer and dates ───────────────────────────────────────────────

    public ILocator Customer => page.Locator("[data-testid='customer']");
    public ILocator DueDate => page.Locator("[data-testid='due-date']");

    public Task ChooseCustomerAsync(string name) =>
        Customer.SelectOptionAsync(new SelectOptionValue { Label = name });

    // ── Lines ────────────────────────────────────────────────────────────

    public ILocator LineDescription => page.Locator("[data-testid='line-description']");
    public ILocator LineQuantity => page.Locator("[data-testid='line-quantity']");
    public ILocator LinePrice => page.Locator("[data-testid='line-price']");
    public ILocator AddLineButton => page.GetByRole(AriaRole.Button, new() { Name = "Add line" });
    public ILocator LineRows => page.Locator("[data-testid='lines'] tr");

    public async Task AddLineAsync(string description, int quantity, string unitPrice)
    {
        await LineDescription.FillAsync(description);
        await LineQuantity.FillAsync(quantity.ToString());
        await LinePrice.FillAsync(unitPrice);
        await AddLineButton.ClickAsync();
    }

    public Task RemoveLineAsync(string description) =>
        page.GetByRole(AriaRole.Button, new() { Name = $"Remove {description}" }).ClickAsync();

    // ── Discount ─────────────────────────────────────────────────────────

    public ILocator DiscountCode => page.Locator("[data-testid='discount-code']");
    public ILocator ApplyDiscountButton => page.Locator("[data-testid='apply-discount']");
    public ILocator DiscountMessage => page.Locator("[data-testid='discount-message']");

    public async Task ApplyDiscountAsync(string code)
    {
        await DiscountCode.FillAsync(code);
        await ApplyDiscountButton.ClickAsync();
    }

    // ── Totals ───────────────────────────────────────────────────────────

    public ILocator Subtotal => page.Locator("[data-testid='subtotal']");
    public ILocator Discount => page.Locator("[data-testid='discount']");
    public ILocator Vat => page.Locator("[data-testid='vat']");

    public ILocator InvoiceTotal => page.Locator("[data-testid='invoice-total']");

    // ── Sending ──────────────────────────────────────────────────────────

    public ILocator SendButton => page.Locator("[data-testid='send-invoice']");
    public ILocator Confirmation => page.Locator("[data-testid='confirmation']");

    public Task SendAsync() => SendButton.ClickAsync();
}
