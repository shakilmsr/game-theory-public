"""Data models for the game theory options engine."""
from dataclasses import dataclass
from typing import Dict, List
from enum import Enum


class Side(Enum):
    BUY = "BUY"
    SELL = "SELL"
    UNKNOWN = "UNKNOWN"


@dataclass
class Quote:
    timestamp: float
    symbol: str
    bid_price: float
    bid_size: int
    ask_price: float
    ask_size: int

    @property
    def mid_price(self) -> float:
        return (self.bid_price + self.ask_price) / 2.0


@dataclass
class Trade:
    timestamp: float
    symbol: str
    price: float
    size: int
    side: Side  # Inferred or explicit aggressor side


@dataclass
class OrderBookLevel:
    price: float
    size: int


@dataclass
class OrderBookSnapshot:
    timestamp: float
    symbol: str
    bids: List[OrderBookLevel]
    asks: List[OrderBookLevel]
