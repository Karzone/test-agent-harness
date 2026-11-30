using System.Net;
using NUnit.Framework;

namespace Ledgerly.ApiTests;

public sealed class InvoiceTests : ApiTestBase
{
    [Test]
    public async Task NewInvoiceStartsAsADraft()
    {
        var invoice = await Ledgerly.CreateInvoiceAsync();

        Assert.That(invoice.Status, Is.EqualTo("Draft"));
        Assert.That(invoice.Number, Is.Null);
        Assert.That(invoice.TotalPence, Is.EqualTo(0));
    }

    [Test]
    public async Task UnknownCustomerIsRejected()
    {
        var response = await Ledgerly.PostInvoiceAsync("nobody");

        Assert.That(response.StatusCode, Is.EqualTo(HttpStatusCode.BadRequest));
    }

    [Test]
    public async Task LinesAddUpToTheSubtotal()
    {
        var invoice = await Ledgerly.CreateInvoiceAsync();
        await Ledgerly.AddLineAsync(invoice.Id, "Consulting (hours)", 3, 9000);
        invoice = await Ledgerly.AddLineAsync(invoice.Id, "Travel", 1, 4500);

        Assert.That(invoice.Lines, Has.Length.EqualTo(2));
        Assert.That(invoice.SubtotalPence, Is.EqualTo(31500));
    }

    [Test]
    public async Task VatIsTwentyPercentOfTheNet()
    {
        var invoice = await Ledgerly.CreateInvoiceAsync();
        invoice = await Ledgerly.AddLineAsync(invoice.Id, "Licence", 2, 5000);

        Assert.That(invoice.VatPence, Is.EqualTo(2000));
        Assert.That(invoice.TotalPence, Is.EqualTo(12000));
    }

    [Test]
    public async Task VatRoundsHalfPenniesUp()
    {
        // 3 x 333p = 999p net; 20% VAT is 199.8p, which rounds to 200p.
        var invoice = await Ledgerly.CreateInvoiceAsync();
        invoice = await Ledgerly.AddLineAsync(invoice.Id, "Stickers", 3, 333);

        Assert.That(invoice.VatPence, Is.EqualTo(200));
        Assert.That(invoice.TotalPence, Is.EqualTo(1199));
    }

    [Test]
    public async Task EarlyPaymentCodeTakesFivePercentOff()
    {
        var invoice = await Ledgerly.CreateInvoiceAsync();
        await Ledgerly.AddLineAsync(invoice.Id, "Support plan", 1, 20000);
        invoice = await Ledgerly.ApplyDiscountAsync(invoice.Id, "EARLY5");

        Assert.That(invoice.DiscountPence, Is.EqualTo(1000));
        Assert.That(invoice.TotalPence, Is.EqualTo(22800));
    }

    [Test]
    public async Task UnknownDiscountCodeIsRejected()
    {
        var invoice = await Ledgerly.CreateInvoiceAsync();
        var response = await Ledgerly.PostDiscountAsync(invoice.Id, "FREESTUFF");

        Assert.That(response.StatusCode, Is.EqualTo(HttpStatusCode.BadRequest));
    }

    [Test]
    public async Task DueDateFollowsTheCustomersTerms()
    {
        var acme = await Ledgerly.CreateInvoiceAsync("acme");
        var bolt = await Ledgerly.CreateInvoiceAsync("bolt");

        Assert.That(acme.DueDate, Is.EqualTo(new DateOnly(2026, 12, 31)));
        Assert.That(bolt.DueDate, Is.EqualTo(new DateOnly(2026, 12, 15)));
    }
}
