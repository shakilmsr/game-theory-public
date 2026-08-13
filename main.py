import logging
import time
from data.models import Trade, Quote, Side
from engine.toxicity import ToxicityTracker
from engine.bayesian import BayesianUpdater
from engine.minimax import MinimaxPricer
from engine.pipeline import AlgorithmicPipeline

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')

def run_simulation():
    # 1. Initialize components
    toxicity = ToxicityTracker(volume_bucket_size=100)
    
    # alpha=0.5 (50% chance of info event)
    # delta=0.5 (if info event, 50% chance it's positive)
    # mu=0.3 (informed trader rate)
    # epsilon=0.1 (noise trader rate)
    bayesian = BayesianUpdater(alpha=0.5, delta=0.5, mu=0.3, epsilon=0.1)
    
    # Minimax bounds: volatility between 15% and 30%
    minimax = MinimaxPricer(min_volatility=0.15, max_volatility=0.30)
    
    pipeline = AlgorithmicPipeline(
        symbol="SPY240719C0550000", # Example option symbol
        toxicity_tracker=toxicity,
        bayesian_updater=bayesian,
        minimax_pricer=minimax,
        ofi_threshold=20.0, # Require significant OFI
        posterior_threshold=0.7 # Require 70% confidence in good news
    )
    
    # 2. Simulate Market Data
    
    # Set underlying spot price (e.g., SPY trading at $545)
    pipeline.on_stock_trade(Trade(time.time(), "SPY", 545.0, 100, Side.UNKNOWN))
    
    # Option Quote
    pipeline.on_option_quote(Quote(time.time(), "SPY240719C0550000", 2.00, 10, 2.10, 10))
    
    # Simulate a flurry of call buying (toxic order flow)
    print("Simulating order flow...")
    for _ in range(5):
        # 50 contracts bought taking the ask
        trade = Trade(time.time(), "SPY240719C0550000", 2.10, 50, Side.BUY)
        pipeline.on_option_trade(trade)

if __name__ == "__main__":
    run_simulation()
