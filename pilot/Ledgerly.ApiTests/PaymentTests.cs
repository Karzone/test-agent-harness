using System.Net;
using NUnit.Framework;

namespace Ledgerly.ApiTests;

public sealed class PaymentTests : ApiTestBase
{
    /// <summary>An issued invoice for Acme: 100.00 net + 20.00 VAT, due 31 December 2026.</summary>
    private async Task<InvoiceDto> IssuedInvoiceAsync()
    {
        var invoice = await Ledgerly.CreateInvoiceAsync("acme");
        await Ledgerly.AddLineAsync(invoice.Id, "Monthly retainer", 1, 10000);
        return await Ledgerly.FinaliseAsync(invoice.Id);
    }

    [Test]
    public async Task PartPaymentReducesTheAmountDue()
    {
        var invoice = await IssuedInvoiceAsync();
        invoice = await Ledgerly.PayAsync(invoice.Id, 5000);

        Assert.That(invoice.AmountDuePence, Is.EqualTo(7000));
    }

    [Test]
    public async Task PayingInFullMarksTheInvoicePaid()
    {
        var invoice = await IssuedInvoiceAsync();
        invoice = await Ledgerly.PayAsync(invoice.Id, 12000);

        Assert.That(invoice.AmountDuePence, Is.EqualTo(0));
        Assert.That(invoice.Status, Is.EqualTo("Paid"));
    }

    [Test]
    public async Task OverpaymentIsRejected()
    {
        var invoice = await IssuedInvoiceAsync();
        var response = await Ledgerly.PostPaymentAsync(invoice.Id, 12001);

        Assert.That(response.StatusCode, Is.EqualTo(HttpStatusCode.BadRequest));
    }

    [Test]
    public async Task InvoiceIsNotOverdueOnItsDueDate()
    {
        var invoice = await IssuedInvoiceAsync();
        var status = await Ledgerly.GetStatusAsync(invoice.Id, invoice.DueDate);

        Assert.That(status.Status, Is.EqualTo("Due"));
    }

    [Test]
    public async Task InvoiceIsOverdueTheDayAfterItsDueDate()
    {
        var invoice = await IssuedInvoiceAsync();
        var status = await Ledgerly.GetStatusAsync(invoice.Id, invoice.DueDate.AddDays(1));

        Assert.That(status.Status, Is.EqualTo("Overdue"));
    }

    [Test]
    public async Task PaidInvoiceIsNeverOverdue()
    {
        var invoice = await IssuedInvoiceAsync();
        await Ledgerly.PayAsync(invoice.Id, 12000);
        var status = await Ledgerly.GetStatusAsync(invoice.Id, invoice.DueDate.AddDays(60));

        Assert.That(status.Status, Is.EqualTo("Paid"));
    }
}
