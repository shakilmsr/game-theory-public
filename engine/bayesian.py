"""Easley, O'Hara, and Srinivas (1998) Bayesian Update Model."""
from data.models import Trade, Side


class BayesianUpdater:
    def __init__(self, alpha: float, delta: float, mu: float, epsilon: float):
        """
        Initialize the Bayesian updater.
        
        :param alpha: Probability that an information event has occurred.
        :param delta: Probability that the news is positive (given an event occurred).
        :param mu: Arrival rate of informed traders.
        :param epsilon: Arrival rate of noise traders.
        """
        self.alpha = alpha
        self.delta = delta
        self.mu = mu
        self.epsilon = epsilon
        
        # P(Good News) initially is alpha * delta
        self.prob_good_news = alpha * delta

    def update_with_trade(self, trade: Trade):
        """
        Update the posterior probability of good news based on an observed trade.
        """
        if trade.side == Side.BUY:
            self._update_on_buy()
        elif trade.side == Side.SELL:
            self._update_on_sell()

    def _update_on_buy(self):
        """
        Bayes' rule update when a buy order (e.g., call buy taking the ask) is observed.
        
        P(Good News | Buy) = P(Buy | Good News) * P(Good News) / P(Buy)
        
        P(Buy | Good News) = mu + epsilon (informed + noise)
        P(Buy | No Good News) = epsilon (only noise)
        
        P(Buy) = P(Buy | Good News) * P(Good News) + P(Buy | No Good News) * (1 - P(Good News))
               = (mu + epsilon) * P(Good News) + epsilon * (1 - P(Good News))
        """
        prior = self.prob_good_news
        
        prob_buy_given_good = self.mu + self.epsilon
        prob_buy_given_not_good = self.epsilon
        
        prob_buy = prob_buy_given_good * prior + prob_buy_given_not_good * (1 - prior)
        
        if prob_buy > 0:
            posterior = (prob_buy_given_good * prior) / prob_buy
            self.prob_good_news = posterior

    def _update_on_sell(self):
        """
        Bayes' rule update when a sell order is observed.
        """
        prior = self.prob_good_news
        
        # Assuming informed traders sell on bad news. Good news means informed traders are NOT selling.
        prob_sell_given_good = self.epsilon
        
        # P(Sell | Bad News) = mu + epsilon
        # P(Bad News) = alpha * (1 - delta)
        # We need P(Sell | Not Good News). 
        # Not Good News = Bad News (prob = alpha*(1-delta)) OR No News (prob = 1 - alpha)
        # Let's simplify and just say informed traders are only active in the direction of the news.
        # This is a simplification for the demo.
        
        # If it's bad news, sell rate is mu + epsilon. If no news, sell rate is epsilon.
        # So P(Sell | Not Good News) is a weighted average, but for simplicity we often just use 
        # a symmetric model where any non-aligned trade is just noise.
        # Let's assume P(Sell | Not Good News) > epsilon because it might be bad news.
        
        # P(Sell) = P(Sell | Good News) * P(Good News) + P(Sell | Not Good News) * (1 - P(Good News))
        prob_sell_given_not_good = self.mu + self.epsilon # Approximating worst case for good news probability
        
        prob_sell = prob_sell_given_good * prior + prob_sell_given_not_good * (1 - prior)
        
        if prob_sell > 0:
            posterior = (prob_sell_given_good * prior) / prob_sell
            self.prob_good_news = posterior

    def get_posterior(self) -> float:
        """Return the current posterior probability of Good News."""
        return self.prob_good_news
