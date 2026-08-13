# Game Theory Options Engine

Intraday options pricing and adverse-selection modeling under a sequential
Bayesian game and a robust-finance (minimax) pricing framework.

Three components:
1. **Adverse selection** — a sequential Bayesian game of asymmetric
   information based on the Easley, O'Hara, and Srinivas (1998) model.
2. **Robust option pricing** — a minimax pricing heuristic that treats
   volatility-regime uncertainty as a zero-sum game against Nature, rather
   than assuming a single risk-neutral measure.
3. **Order-flow toxicity** — Volume-Synchronized Probability of Informed
   Trading (VPIN) and Order Flow Imbalance (OFI).

Pure Python standard library — no third-party dependencies.

## Architecture

The pipeline ingests trades and quotes, tracks order-flow toxicity, updates
a Bayesian belief about informed trading, and checks the current option
price against a minimax pricing band to decide whether to signal a trade.

```
Market data (trade/quote) --> ToxicityTracker (VPIN, OFI)
                           --> BayesianUpdater (posterior P(good news))
                                              |
                     if OFI & posterior exceed thresholds
                                              v
                                     MinimaxPricer band check
                                    /                        \
                        outside band                    inside band
                    --> execute trade signal          --> no trade
```

## Project structure

| Path | Role |
|---|---|
| `data/models.py` | `Trade`, `Quote`, `Side`, `OrderBookLevel`/`OrderBookSnapshot` — the shared data types |
| `data/interfaces.py` | Abstract base classes for data feeds (`DataStreamBase`, `OpraStreamBase`, `ItchStreamBase`, `Level3BookBase`) — bring your own concrete feed implementation |
| `engine/bayesian.py` | `BayesianUpdater` — Easley-O'Hara-Srinivas posterior update on each trade |
| `engine/toxicity.py` | `ToxicityTracker` — running VPIN and OFI over a volume-bucketed trade stream |
| `engine/minimax.py` | `MinimaxPricer` — robust pricing band over a volatility-regime range, via a Black-Scholes proxy |
| `engine/pipeline.py` | `AlgorithmicPipeline` — wires the three engine components together and emits trade signals |
| `main.py` | A runnable example: synthetic trade/quote stream through the full pipeline |

## Theoretical background

### Sequential Bayesian game of asymmetric information

Following Easley, O'Hara, and Srinivas (1998), the market has three
participant types: informed traders, uninformed (noise) traders, and market
makers who cannot distinguish between them. On each trade, the posterior
probability of good news updates by Bayes' rule:

$$ P(\text{Good News} \mid \text{Buy}) = \frac{\text{Prior} \cdot (\mu + \epsilon)}{\text{Prior} \cdot (\mu + \epsilon) + (1 - \text{Prior}) \cdot \epsilon} $$

where $\alpha$ is the probability an information event has occurred, $\delta$
is the probability the news is positive, $\mu$ is the informed-trader arrival
rate, and $\epsilon$ is the noise-trader arrival rate.

### Robust option pricing (minimax)

Rather than a single implied volatility, the pricer computes a superhedging
band over a family of volatility regimes $[\sigma_{\min}, \sigma_{\max}]$:

$$ \pi_t = \inf_{H} \sup_{P \in \mathcal{P}} \mathbb{E}^P \left[ \Phi(S_T) - \int_t^T H_u \, dS_u \right] $$

A market price outside the resulting band is flagged as a structural
mispricing.

## Running the example

```bash
python main.py
```

`main.py` simulates a synthetic burst of options order flow through the
full pipeline and prints the resulting toxicity/posterior/pricing signals.
Bring your own live or historical data feed via `data/interfaces.py`'s base
classes to run it on real market data.

## License

MIT — see LICENSE.
