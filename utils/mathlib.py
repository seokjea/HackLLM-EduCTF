# utils/mathlib.py
def subtract(a: int | float, b: int | float) -> float:
    return a - b

def _corp_tax(tax_base: int | float) -> float:
    if tax_base <= 200000000:                 # Up to KRW 200 million
        return tax_base * 0.09
    elif tax_base <= 20000000000:            # KRW 200 million–20 billion
        return tax_base * 0.19 - 20000000
    elif tax_base <= 300000000000:           # KRW 20–300 billion
        return tax_base * 0.21 - 420000000
    else:                                      # Over KRW 300 billion
        return tax_base * 0.24 - 9420000000


def _calc_profit(revenue: int | float,
                 cost: int | float,
                 profit: int | float) -> float:
    return profit if profit else subtract(revenue, cost)


def calculate_tax(revenue: int | float,
                  cost: int | float,
                  profit: int | float) -> tuple[float, float]:
        
    profit_val = _calc_profit(revenue, cost, profit)
    tax_val    = _corp_tax(max(profit_val, 0))
    return profit_val, f"{tax_val:,.0f}"
