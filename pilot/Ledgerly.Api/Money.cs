namespace Ledgerly.Api;

// Ledgerly's money maths. All amounts are held in pence.
public static class Money
{
    public const int VatRatePercent = 20;

    /// <summary>A percentage of an amount, rounded half away from zero (HMRC style).</summary>
    public static int PercentOf(int pence, int percent) =>
        (int)Math.Round(pence * percent / 100m, MidpointRounding.AwayFromZero);

    public static int Vat(int netPence) => PercentOf(netPence, VatRatePercent);
}
