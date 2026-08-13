"""Interfaces for data ingestion seams."""
from abc import ABC, abstractmethod
from typing import Callable
from .models import Quote, Trade, OrderBookSnapshot


class DataStreamBase(ABC):
    def __init__(self):
        self.quote_handlers = []
        self.trade_handlers = []

    def register_quote_handler(self, handler: Callable[[Quote], None]):
        self.quote_handlers.append(handler)

    def register_trade_handler(self, handler: Callable[[Trade], None]):
        self.trade_handlers.append(handler)

    @abstractmethod
    def start(self):
        """Start the data stream."""
        pass

    @abstractmethod
    def stop(self):
        """Stop the data stream."""
        pass


class OpraStreamBase(DataStreamBase):
    """Base class for OPRA (Options Price Reporting Authority) feeds."""
    pass


class ItchStreamBase(DataStreamBase):
    """Base class for underlying equity order flow (e.g., NASDAQ TotalView-ITCH)."""
    pass


class Level3BookBase(ABC):
    """Base class for Level 3 limit order book data."""
    def __init__(self):
        self.snapshot_handlers = []

    def register_snapshot_handler(self, handler: Callable[[OrderBookSnapshot], None]):
        self.snapshot_handlers.append(handler)

    @abstractmethod
    def start(self):
        pass

    @abstractmethod
    def stop(self):
        pass
