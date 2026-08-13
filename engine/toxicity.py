"""Volume-Synchronized Probability of Informed Trading (VPIN) and Order Flow Imbalance."""
from collections import deque
from data.models import Trade, Side


class ToxicityTracker:
    def __init__(self, volume_bucket_size: int):
        self.volume_bucket_size = volume_bucket_size
        self.current_volume = 0
        self.buy_volume = 0
        self.sell_volume = 0
        self.historical_vpin = deque(maxlen=50) # Keep history of VPINs for normalization/stats

    def process_trade(self, trade: Trade) -> float:
        """
        Process a trade and return current VPIN if a bucket completes, else None.
        Returns the instantaneous VPIN for the current bucket state otherwise.
        """
        if trade.side == Side.BUY:
            self.buy_volume += trade.size
        elif trade.side == Side.SELL:
            self.sell_volume += trade.size

        self.current_volume += trade.size

        if self.current_volume >= self.volume_bucket_size:
            vpin = self._calculate_vpin()
            self.historical_vpin.append(vpin)
            self._reset_bucket()
            return vpin
        
        # Optionally, return a running estimate of OFI instead of waiting for a full bucket
        return self._calculate_ofi()

    def _calculate_vpin(self) -> float:
        if self.current_volume == 0:
            return 0.0
        return abs(self.buy_volume - self.sell_volume) / self.current_volume

    def _calculate_ofi(self) -> float:
        """Order Flow Imbalance (unnormalized by total volume in bucket)."""
        return self.buy_volume - self.sell_volume

    def _reset_bucket(self):
        self.current_volume = 0
        self.buy_volume = 0
        self.sell_volume = 0
