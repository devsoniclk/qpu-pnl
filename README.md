# qpu-pnl

Unit economics for companies that sell quantum computer time.

A quantum computer does not sell 8,760 hours a year. Daily calibration, maintenance and downtime come first, then utilisation of what is left, split across on-demand, reserved and research tiers at very different prices. Against that sit fast-depreciating processors, refrigerators, control electronics and a large specialist team.

qpu-pnl builds the one-year P&L from those inputs and answers the business-model questions: cost per sold hour, breakeven price, breakeven utilisation, margin, payback, and which driver moves profit most.

```
qpu-pnl examples/model.json
qpu-pnl examples/model.json --utilisation 0.35 --calibration 5
qpu-pnl model.json --json
```

**The example model is a placeholder.** For public price context, Amazon Braket lists hourly reservation rates for several QPUs on its pricing page, and IBM publishes per-minute plan prices; your costs and achievable utilisation are your own.

## Install

```bash
pip install "git+https://github.com/devsoniclk/qpu-pnl.git"
```

## Related work

Papers discuss breakeven QPU prices for specific workloads (for example arXiv 2611.34889 on chemistry). We found no open model of a provider's own unit economics.

MIT licensed. No dependencies.
