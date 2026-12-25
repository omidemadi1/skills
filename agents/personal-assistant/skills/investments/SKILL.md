---
name: investments
description: Portfolio arithmetic for a holdings file the user provides: total value, allocation by asset class, drift from target, and the amounts needed to get back to target. Use when the user asks about their portfolio, allocation, balance between asset classes, or how far they are from target. Never gives advice on what to buy or sell.
---

# Investments

Reads the holdings file the user maintains (symbol, quantity, price). It reports arithmetic. It does not recommend anything.

## Running it

`python scripts/portfolio.py report`

If the holdings file is elsewhere, pass `--file PATH`. Nothing is stored.

## How to answer

- Lead with the total, then allocation against target, then any class outside the drift threshold.
- Keep the disclaimer the script prints. Do not drop it.
- Symbols not listed in `asset_classes` are named as unclassified. Ask the user to classify them; do not guess.

## Rules

- Never say what to buy, sell, or hold.
- Never predict returns or say a holding "will" do anything.
- The targets belong to the user. If they ask whether the targets are right, explain the trade-offs in general terms and leave the choice to them.
- Not investment advice. Suggest a qualified adviser for decisions about real money.
