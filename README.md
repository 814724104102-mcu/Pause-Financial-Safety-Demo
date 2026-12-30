# Pause · Financial safety simulator

[![Checks](https://github.com/814724104102-mcu/Pause-Financial-Safety-Demo/actions/workflows/checks.yml/badge.svg)](https://github.com/814724104102-mcu/Pause-Financial-Safety-Demo/actions/workflows/checks.yml)

Pause demonstrates how a financial app could slow down a risky decision. Explore six scripted scenarios or build a fictional payment example with your own amount, pressure signals and recipient context.

![Pause payment simulator and hard block](docs/demo.png)

## Run the demo

Use Python 3.12 on Linux or macOS. The first launch downloads the Reflex frontend toolchain and JavaScript packages.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
reflex run
```

Open the frontend address printed by Reflex, normally http://localhost:3000. Keep the development server on a trusted machine.

## Try a walkthrough

1. Skip setup for the sample ₹500–₹2,000 payment band, or choose another band.
2. Expand **Try your own payment scenario**. Enter 25000 and check all four warning signs. Inspect the simulated hard block, then choose **Keep me protected**.
3. Launch the family emergency scenario. The continue option requires a 12-second pause and an acknowledgement of independent verification.
4. Inspect the firewall and Guardian Brain. Compare the layer results and decision timeline. The gear opens the judge controls for demo reset.

## How scoring works

The deterministic score weights manipulation at 30%, baseline mismatch and amount at 20% each, and irreversibility and channel distrust at 15% each. The five levels start at 0, 20, 40, 60 and 80. They progress from quiet recording to a badge, warning, timed verification and a typed override. Scripted examples use fixed inputs for repeatability. The custom check uses the selected typical payment band and replaces the previous custom card.

**Use fictional data only.** Reflex processes input on the server. The simulated phone, traffic, trusted contact messages and payments do not access actual accounts or send money. Scores are illustrative, not fraud probabilities. A low score does not establish safety.

## Verify

```sh
python -m pip install pytest
python -m pytest -q
```

Tests cover scoring boundaries, baseline changes, overlapping scans, decision gates and reset behavior. The original [design blueprint](assets/pause-hackathon-blueprint.md) describes the wider concept.

For a mobile browser smoke test, install the Playwright Python package and run `python scripts/browser_check.py` against the running app on localhost port 3000 with Chromium at /usr/bin/chromium.
