using System.Net.Http.Json;

namespace Ledgerly.ApiTests;

// What the tests expect the API to send back. These mirror the API's contract;
// when the contract changes on purpose, this is the file that goes stale.

public sealed record LineDto(string Description, int Quantity, int UnitPricePence, int NetPence);

public sealed record InvoiceDto(
    string Id,
    string CustomerId,
    string? Number,
    string Status,
    LineDto[] Lines,
    int SubtotalPence,
    int DiscountPence,
    int VatPence,
    int TotalPence,
    int AmountDuePence,
    DateOnly IssueDate,
    DateOnly DueDate);

public sealed record StatusDto(string Id, string Status, DateOnly AsOf);

public sealed record ConvertedTotalDto(string Id, string Currency, decimal Total);

/// <summary>
/// The tests' view of the API: one method per endpoint. The API equivalent of
/// a page object, so routes and payload shapes live in one place.
/// </summary>
public sealed class LedgerlyClient(HttpClient http)
{
    public static readonly DateOnly IssueDate = new(2026, 12, 1);

    // ── Invoices ─────────────────────────────────────────────────────────

    public Task<HttpResponseMessage> PostInvoiceAsync(string customerId) =>
        http.PostAsJsonAsync("/invoices", new { customerId, issueDate = IssueDate });

    public async Task<InvoiceDto> CreateInvoiceAsync(string customerId = "acme")
    {
        var response = await PostInvoiceAsync(customerId);
        return await Read<InvoiceDto>(response);
    }

    public async Task<InvoiceDto> GetInvoiceAsync(string id) =>
        (await http.GetFromJsonAsync<InvoiceDto>($"/invoices/{id}"))!;

    // ── Lines ────────────────────────────────────────────────────────────

    /// <summary>Returns the raw response so tests can assert on rejected lines as well as accepted ones.</summary>
    public Task<HttpResponseMessage> PostLineAsync(string invoiceId, string description, int quantity, int unitPricePence) =>
        http.PostAsJsonAsync($"/invoices/{invoiceId}/lines", new { description, quantity, unitPricePence });

    public async Task<InvoiceDto> AddLineAsync(string invoiceId, string description, int quantity, int unitPricePence) =>
        await Read<InvoiceDto>(await PostLineAsync(invoiceId, description, quantity, unitPricePence));

    // ── Discounts ────────────────────────────────────────────────────────

    public Task<HttpResponseMessage> PostDiscountAsync(string invoiceId, string code) =>
        http.PostAsJsonAsync($"/invoices/{invoiceId}/discount", new { code });

    public async Task<InvoiceDto> ApplyDiscountAsync(string invoiceId, string code) =>
        await Read<InvoiceDto>(await PostDiscountAsync(invoiceId, code));

    // ── Issuing ──────────────────────────────────────────────────────────

    public Task<HttpResponseMessage> PostFinaliseAsync(string invoiceId) =>
        http.PostAsync($"/invoices/{invoiceId}/finalise", null);

    public async Task<InvoiceDto> FinaliseAsync(string invoiceId) =>
        await Read<InvoiceDto>(await PostFinaliseAsync(invoiceId));

    // ── Payments ─────────────────────────────────────────────────────────

    public Task<HttpResponseMessage> PostPaymentAsync(string invoiceId, int amountPence) =>
        http.PostAsJsonAsync($"/invoices/{invoiceId}/payments", new { amountPence });

    public async Task<InvoiceDto> PayAsync(string invoiceId, int amountPence) =>
        await Read<InvoiceDto>(await PostPaymentAsync(invoiceId, amountPence));

    // ── Status and currency ──────────────────────────────────────────────

    public async Task<StatusDto> GetStatusAsync(string invoiceId, DateOnly asOf) =>
        (await http.GetFromJsonAsync<StatusDto>($"/invoices/{invoiceId}/status?asOf={asOf:yyyy-MM-dd}"))!;

    public Task<HttpResponseMessage> GetTotalInAsync(string invoiceId, string currency) =>
        http.GetAsync($"/invoices/{invoiceId}/total-in/{currency}");

    public async Task<ConvertedTotalDto> TotalInAsync(string invoiceId, string currency) =>
        await Read<ConvertedTotalDto>(await GetTotalInAsync(invoiceId, currency));

    private static async Task<T> Read<T>(HttpResponseMessage response)
    {
        response.EnsureSuccessStatusCode();
        return (await response.Content.ReadFromJsonAsync<T>())!;
    }
}
