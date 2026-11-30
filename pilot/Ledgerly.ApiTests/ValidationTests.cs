using System.Net;
using NUnit.Framework;

namespace Ledgerly.ApiTests;

public sealed class ValidationTests : ApiTestBase
{
    [Test]
    public async Task NegativeQuantityIsRejected()
    {
        var invoice = await Ledgerly.CreateInvoiceAsync();
        var response = await Ledgerly.PostLineAsync(invoice.Id, "Refund?", -2, 5000);

        Assert.That(response.StatusCode, Is.EqualTo(HttpStatusCode.BadRequest));
    }

    [Test]
    public async Task ZeroQuantityIsRejected()
    {
        var invoice = await Ledgerly.CreateInvoiceAsync();
        var response = await Ledgerly.PostLineAsync(invoice.Id, "Nothing", 0, 5000);

        Assert.That(response.StatusCode, Is.EqualTo(HttpStatusCode.BadRequest));
    }

    [Test]
    public async Task NegativePriceIsRejected()
    {
        var invoice = await Ledgerly.CreateInvoiceAsync();
        var response = await Ledgerly.PostLineAsync(invoice.Id, "Credit", 1, -100);

        Assert.That(response.StatusCode, Is.EqualTo(HttpStatusCode.BadRequest));
    }
}
