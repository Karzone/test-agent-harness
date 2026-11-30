using System.Net;
using NUnit.Framework;

namespace Ledgerly.ApiTests;

public sealed class IssuingTests : ApiTestBase
{
    [Test]
    public async Task FinalisingGivesTheInvoiceANumber()
    {
        var invoice = await Ledgerly.CreateInvoiceAsync();
        await Ledgerly.AddLineAsync(invoice.Id, "Design work", 1, 15000);
        invoice = await Ledgerly.FinaliseAsync(invoice.Id);

        Assert.That(invoice.Number, Does.Match(@"^INV-\d{4}$"));
        Assert.That(invoice.Status, Is.EqualTo("Issued"));
    }

    [Test]
    public async Task AnEmptyInvoiceCannotBeFinalised()
    {
        var invoice = await Ledgerly.CreateInvoiceAsync();
        var response = await Ledgerly.PostFinaliseAsync(invoice.Id);

        Assert.That(response.StatusCode, Is.EqualTo(HttpStatusCode.Conflict));
    }

    [Test]
    public async Task AnIssuedInvoiceCannotBeEdited()
    {
        var invoice = await Ledgerly.CreateInvoiceAsync();
        await Ledgerly.AddLineAsync(invoice.Id, "Design work", 1, 15000);
        await Ledgerly.FinaliseAsync(invoice.Id);

        var response = await Ledgerly.PostLineAsync(invoice.Id, "Extra", 1, 100);

        Assert.That(response.StatusCode, Is.EqualTo(HttpStatusCode.Conflict));
    }
}
