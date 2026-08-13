"""Algorithmic Pipeline orchestrating the game theory engine."""
import logging
from typing import Optional
from data.models import Trade, Quote
from engine.toxicity import ToxicityTracker
from engine.bayesian import BayesianUpdater
from engine.minimax import MinimaxPricer

logger = logging.getLogger(__name__)

class AlgorithmicPipeline:
    def __init__(
        self,
        symbol: str,
        toxicity_tracker: ToxicityTracker,
        bayesian_updater: BayesianUpdater,
        minimax_pricer: MinimaxPricer,
        ofi_threshold: float,
        posterior_threshold: float,
    ):
        """
        Initialize the pipeline.
        
        :param symbol: The option symbol to trade.
        :param toxicity_tracker: Instance of ToxicityTracker.
        :param bayesian_updater: Instance of BayesianUpdater.
        :param minimax_pricer: Instance of MinimaxPricer.
        :param ofi_threshold: Threshold for OFI to consider it a toxic signal.
        :param posterior_threshold: Threshold for the Bayesian posterior probability 
                                    to trigger a trade.
        """
        self.symbol = symbol
        self.toxicity_tracker = toxicity_tracker
        self.bayesian_updater = bayesian_updater
        self.minimax_pricer = minimax_pricer
        
        self.ofi_threshold = ofi_threshold
        self.posterior_threshold = posterior_threshold
        
        # State
        self.current_spot_price: Optional[float] = None
        self.current_option_price: Optional[float] = None
        
        # For simplicity, assuming a fixed strike and expiry for this pipeline instance
        # In a real system, you'd manage an entire options chain.
        self.strike = 100.0  
        self.time_to_expiry = 30 / 365.0 

    def on_stock_trade(self, trade: Trade):
        """Handle trades in the underlying stock."""
        # Update spot price for pricing models
        self.current_spot_price = trade.price
        
        # Cross-market signaling: Stock OFI could also feed into the Bayesian model
        # For this demo, we focus on the options trade flow.

    def on_option_quote(self, quote: Quote):
        """Handle quote updates for the option."""
        if quote.symbol == self.symbol:
            self.current_option_price = quote.mid_price

    def on_option_trade(self, trade: Trade):
        """Handle trades in the option."""
        if trade.symbol != self.symbol:
            return

        # 1. Order Flow Toxicity Tracking
        vpin = self.toxicity_tracker.process_trade(trade)
        ofi = self.toxicity_tracker._calculate_ofi()
        
        # 2. Bayesian Update (EOS Model)
        self.bayesian_updater.update_with_trade(trade)
        posterior = self.bayesian_updater.get_posterior()
        
        # Signal Generation Logic
        if ofi > self.ofi_threshold and posterior > self.posterior_threshold:
            logger.info(f"[{trade.timestamp}] Informed Trading Event Detected!")
            logger.info(f"OFI: {ofi:.2f}, Posterior P(Good News): {posterior:.4f}")
            
            # 3. Minimax Filter
            if self.current_spot_price and self.current_option_price:
                is_mispriced = self.minimax_pricer.is_mispriced(
                    self.current_option_price, 
                    self.current_spot_price, 
                    self.strike, 
                    self.time_to_expiry
                )
                
                if is_mispriced:
                    logger.info("Minimax Filter Passed: Option is structurally mispriced.")
                    self._execute_trade("BUY", self.current_option_price)
                else:
                    logger.info("Minimax Filter Failed: Option is within pricing band. No trade.")

    def _execute_trade(self, side: str, price: float):
        """
        4. Execution
        Emit signals for aggressive limit orders.
        """
        logger.warning(f"EXECUTE SIGNAL: {side} {self.symbol} at ~{price}")
        # Send to execution venue
