using NUnit.Framework;
using Reqnroll;
using Ledgerly.UiTests.Pages;
using Ledgerly.UiTests.Support;
using static Microsoft.Playwright.Assertions;

namespace Ledgerly.UiTests.Steps;

[Binding]
public sealed class InvoiceSteps(BrowserSession session)
{
    private InvoicePage Invoice => new(session.Page);

    [Given("a new invoice for {string}")]
    public async Task GivenANewInvoiceFor(string customer)
    {
        await Expect(session.Page).ToHaveTitleAsync("Ledgerly");
        await Invoice.ChooseCustomerAsync(customer);
    }

    [When("I choose the customer {string}")]
    public async Task WhenIChooseTheCustomer(string customer)
    {
        await Invoice.ChooseCustomerAsync(customer);
    }

    [When("I add a line {string} of {int} at {string}")]
    public async Task WhenIAddALine(string description, int quantity, string unitPrice)
    {
        await Invoice.AddLineAsync(description, quantity, unitPrice);
    }

    [When("I remove the line {string}")]
    public async Task WhenIRemoveTheLine(string description)
    {
        await Invoice.RemoveLineAsync(description);
    }

    [When("I apply the discount code {string}")]
    public async Task WhenIApplyTheDiscountCode(string code)
    {
        await Invoice.ApplyDiscountAsync(code);
    }

    [When("I send the invoice")]
    public async Task WhenISendTheInvoice()
    {
        await Invoice.SendAsync();
    }

    [Then("the invoice has {int} line(s)")]
    public async Task ThenTheInvoiceHasLines(int expected)
    {
        await Expect(Invoice.LineRows).ToHaveCountAsync(expected);
    }

    [Then("the subtotal is {string}")]
    public async Task ThenTheSubtotalIs(string expected)
    {
        await Expect(Invoice.Subtotal).ToHaveTextAsync(expected);
    }

    [Then("the discount is {string}")]
    public async Task ThenTheDiscountIs(string expected)
    {
        await Expect(Invoice.Discount).ToHaveTextAsync(expected);
    }

    [Then("the VAT is {string}")]
    public async Task ThenTheVatIs(string expected)
    {
        await Expect(Invoice.Vat).ToHaveTextAsync(expected);
    }

    [Then("the total is {string}")]
    public async Task ThenTheTotalIs(string expected)
    {
        // Reads the total once, straight away. Fine while totals update synchronously.
        var actual = await Invoice.InvoiceTotal.InnerTextAsync();
        Assert.That(actual, Is.EqualTo(expected));
    }

    [Then("I see the discount error {string}")]
    public async Task ThenISeeTheDiscountError(string expected)
    {
        await Expect(Invoice.DiscountMessage).ToHaveTextAsync(expected);
    }

    [Then("the due date is {string}")]
    public async Task ThenTheDueDateIs(string expected)
    {
        await Expect(Invoice.DueDate).ToHaveTextAsync(expected);
    }

    [Then("I see the confirmation {string}")]
    public async Task ThenISeeTheConfirmation(string expected)
    {
        await Expect(Invoice.Confirmation).ToHaveTextAsync(expected);
    }

    [Then("no more lines can be added")]
    public async Task ThenNoMoreLinesCanBeAdded()
    {
        await Expect(Invoice.AddLineButton).ToBeDisabledAsync();
    }

    [Then("the invoice cannot be sent yet")]
    public async Task ThenTheInvoiceCannotBeSentYet()
    {
        await Expect(Invoice.SendButton).ToBeDisabledAsync();
    }
}
