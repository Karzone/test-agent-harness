using System.Net;
using NUnit.Framework;

namespace Ledgerly.ApiTests;

public sealed class CurrencyTests : ApiTestBase
{
    [Test]
    public async Task TotalCanBeShownInEuros()
    {
        var invoice = await Ledgerly.CreateInvoiceAsync();
        await Ledgerly.AddLineAsync(invoice.Id, "Licence", 1, 10000);

        var converted = await Ledgerly.TotalInAsync(invoice.Id, "EUR");

        Assert.That(converted.Currency, Is.EqualTo("EUR"));
        Assert.That(converted.Total, Is.EqualTo(138.00m));
    }

    [Test]
    public async Task UnsupportedCurrencyIsRejected()
    {
        var invoice = await Ledgerly.CreateInvoiceAsync();
        var response = await Ledgerly.GetTotalInAsync(invoice.Id, "XYZ");

        Assert.That(response.StatusCode, Is.EqualTo(HttpStatusCode.BadRequest));
    }
}
