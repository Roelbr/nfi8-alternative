"""Ten-year compounding projection for the NFI8 variant (not a backtest).

Monthly compounding of an assumed yearly return, optional monthly deposit at the start of each
month, and a capacity haircut: above 50 000 USD the yearly return is cut to 75 %, above 100 000 to
50 % (worse fills on the smaller coins of the top 40 as trades grow)."""
START = 1000.0
SCEN = {
    "Cautious (10 %/yr)": [0.10] * 10,
    "Middle (25 %/yr)": [0.25] * 10,
    "Good (50 %/yr)": [0.50] * 10,
    "Middle, bad first year (-30 %, then 25 %/yr)": [-0.30] + [0.25] * 9,
}


def path(rates, dep):
    w, out = START, []
    for R in rates:
        for _ in range(12):
            w += dep
            r = R * (0.5 if w > 100_000 else 0.75 if w > 50_000 else 1.0) if R > 0 else R
            w *= (1 + r) ** (1 / 12)
        out.append(w)
    return out


def fmt(x):
    return f"{x:,.0f}".replace(",", " ")


if __name__ == "__main__":
  for name, rates in SCEN.items():
      cols = [path(rates, d) for d in (0, 50, 100)]
      print(f"\n### {name}\n")
      print("| Year | No deposits | + 50 USD / month | + 100 USD / month | Deposited (50 / 100) |")
      print("|---|---|---|---|---|")
      for y in range(10):
          print(f"| {y + 1} | {fmt(cols[0][y])} | {fmt(cols[1][y])} | {fmt(cols[2][y])} | "
                f"{fmt(START + 600 * (y + 1))} / {fmt(START + 1200 * (y + 1))} |")
