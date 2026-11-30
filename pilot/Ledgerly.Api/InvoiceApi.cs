using System.Collections.Concurrent;

namespace Ledgerly.Api;

// Ledgerly's invoicing backend: the "product code" for the pilot. The harness must never edit it.
// All money is held in pence. Dates are ISO yyyy-MM-dd.

public sealed record Customer(string Id, string Name, int PaymentTermsDays);

public sealed record CreateInvoiceRequest(string CustomerId, DateOnly IssueDate);

public sealed record AddLineRequest(string Description, int Quantity, int UnitPricePence);

public sealed record DiscountRequest(string Code);

public sealed record PaymentRequest(int AmountPence);

public sealed record LineResponse(string Description, int Quantity, int UnitPricePence, int NetPence);

public sealed record InvoiceResponse(
    string Id,
    string CustomerId,
    string? Number,
    string Status,
    LineResponse[] Lines,
    int SubtotalPence,
    int DiscountPence,
    int VatPence,
    int TotalPence,
    int AmountDuePence,
    DateOnly IssueDate,
    DateOnly DueDate);

public sealed record StatusResponse(string Id, string Status, DateOnly AsOf);

public sealed record ConvertedTotalResponse(string Id, string Currency, decimal Total);

public sealed record ErrorResponse(string Error);

public sealed class Invoice(string id, Customer customer, DateOnly issueDate)
{
    public string Id { get; } = id;
    public Customer Customer { get; } = customer;
    public DateOnly IssueDate { get; } = issueDate;
    public List<LineResponse> Lines { get; } = [];
    public int DiscountPercent { get; set; }
    public int PaidPence { get; set; }
    public string? Number { get; set; }
}

public static class InvoiceApi
{
    private static readonly Customer[] Customers =
    [
        new("acme", "Acme Ltd", 30),
        new("bolt", "Bolt & Co", 14),
    ];

    /// <summary>Builds the app. Tests call this to host the API in-process on a free port.</summary>
    public static WebApplication Create(string[] args, string? url = null)
    {
        var builder = WebApplication.CreateBuilder(args);
        builder.Logging.SetMinimumLevel(LogLevel.Warning);
        var app = builder.Build();
        if (url is not null) app.Urls.Add(url);

        var invoices = new ConcurrentDictionary<string, Invoice>();
        var nextNumber = 0;

        app.MapGet("/customers", () => Customers);

        app.MapPost("/invoices", (CreateInvoiceRequest request) =>
        {
            var customer = Customers.FirstOrDefault(c => c.Id == request.CustomerId);
            if (customer is null) return Results.BadRequest(new ErrorResponse("Unknown customer"));

            var invoice = new Invoice(Guid.NewGuid().ToString("N")[..8], customer, request.IssueDate);
            invoices[invoice.Id] = invoice;
            return Results.Created($"/invoices/{invoice.Id}", ToResponse(invoice));
        });

        app.MapGet("/invoices/{id}", (string id) =>
            invoices.TryGetValue(id, out var invoice) ? Results.Ok(ToResponse(invoice)) : NoSuchInvoice());

        app.MapPost("/invoices/{id}/lines", (string id, AddLineRequest request) =>
        {
            if (!invoices.TryGetValue(id, out var invoice)) return NoSuchInvoice();
            if (invoice.Number is not null) return Results.Conflict(new ErrorResponse("Invoice already issued"));

            // A line must be for at least one unit, at a price that is not negative.
            if (request.Quantity <= 0) return Results.BadRequest(new ErrorResponse("Quantity must be at least 1"));
            if (request.UnitPricePence < 0) return Results.BadRequest(new ErrorResponse("Unit price cannot be negative"));

            var net = request.Quantity * request.UnitPricePence;
            invoice.Lines.Add(new LineResponse(request.Description, request.Quantity, request.UnitPricePence, net));
            return Results.Ok(ToResponse(invoice));
        });

        app.MapPost("/invoices/{id}/discount", (string id, DiscountRequest request) =>
        {
            if (!invoices.TryGetValue(id, out var invoice)) return NoSuchInvoice();
            if (!string.Equals(request.Code, "EARLY5", StringComparison.OrdinalIgnoreCase))
            {
                return Results.BadRequest(new ErrorResponse("Unknown discount code"));
            }

            invoice.DiscountPercent = 5;
            return Results.Ok(ToResponse(invoice));
        });

        app.MapPost("/invoices/{id}/finalise", (string id) =>
        {
            if (!invoices.TryGetValue(id, out var invoice)) return NoSuchInvoice();
            if (invoice.Lines.Count == 0) return Results.Conflict(new ErrorResponse("An invoice needs at least one line"));

            invoice.Number ??= $"INV-{Interlocked.Increment(ref nextNumber):0000}";
            return Results.Ok(ToResponse(invoice));
        });

        app.MapPost("/invoices/{id}/payments", (string id, PaymentRequest request) =>
        {
            if (!invoices.TryGetValue(id, out var invoice)) return NoSuchInvoice();
            if (invoice.Number is null) return Results.Conflict(new ErrorResponse("Only an issued invoice can be paid"));

            var due = Totals(invoice).Total - invoice.PaidPence;
            if (request.AmountPence <= 0 || request.AmountPence > due)
            {
                return Results.BadRequest(new ErrorResponse($"Payment must be between 1 and {due} pence"));
            }

            invoice.PaidPence += request.AmountPence;
            return Results.Ok(ToResponse(invoice));
        });

        app.MapGet("/invoices/{id}/status", (string id, DateOnly asOf) =>
            invoices.TryGetValue(id, out var invoice)
                ? Results.Ok(new StatusResponse(invoice.Id, StatusOn(invoice, asOf), asOf))
                : NoSuchInvoice());

        app.MapGet("/invoices/{id}/total-in/{currency}", (string id, string currency) =>
        {
            if (!invoices.TryGetValue(id, out var invoice)) return NoSuchInvoice();
            if (!FxRates.SandboxAvailable())
            {
                return Results.Problem("The FX rates provider is unavailable.", statusCode: StatusCodes.Status503ServiceUnavailable);
            }
            if (FxRates.RateFor(currency) is not { } rate) return Results.BadRequest(new ErrorResponse("Unsupported currency"));

            var total = Math.Round(Totals(invoice).Total / 100m * rate, 2, MidpointRounding.AwayFromZero);
            return Results.Ok(new ConvertedTotalResponse(invoice.Id, currency.ToUpperInvariant(), total));
        });

        return app;
    }

    private static IResult NoSuchInvoice() => Results.NotFound(new ErrorResponse("No such invoice"));

    private static DateOnly DueDate(Invoice invoice) => invoice.IssueDate.AddDays(invoice.Customer.PaymentTermsDays);

    /// <summary>Draft until issued; then Paid, Overdue (after the due date) or Due.</summary>
    private static string StatusOn(Invoice invoice, DateOnly asOf)
    {
        if (invoice.Number is null) return "Draft";
        if (Totals(invoice).Total - invoice.PaidPence == 0) return "Paid";
        return asOf > DueDate(invoice) ? "Overdue" : "Due";
    }

    private static (int Subtotal, int Discount, int Vat, int Total) Totals(Invoice invoice)
    {
        var subtotal = invoice.Lines.Sum(l => l.NetPence);
        var discount = Money.PercentOf(subtotal, invoice.DiscountPercent);
        var vat = Money.Vat(subtotal - discount);
        return (subtotal, discount, vat, subtotal - discount + vat);
    }

    private static InvoiceResponse ToResponse(Invoice invoice)
    {
        var totals = Totals(invoice);
        return new InvoiceResponse(
            invoice.Id,
            invoice.Customer.Id,
            invoice.Number,
            invoice.Number is null ? "Draft" : totals.Total == invoice.PaidPence ? "Paid" : "Issued",
            [.. invoice.Lines],
            totals.Subtotal,
            totals.Discount,
            totals.Vat,
            totals.Total,
            totals.Total - invoice.PaidPence,
            invoice.IssueDate,
            DueDate(invoice));
    }
}
