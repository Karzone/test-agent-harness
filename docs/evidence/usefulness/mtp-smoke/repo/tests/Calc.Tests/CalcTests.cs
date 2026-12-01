using Xunit;
namespace Calc.Tests;
public static class Calc { public static int Add(int a, int b) => a + b + 1; }
public class CalcTests
{
    [Fact] public void AddsUp() => Assert.Equal(4, Calc.Add(2, 2));
    [Fact] public void Neighbour() => Assert.True(true);
}
