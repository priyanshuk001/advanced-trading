"""
Signal Quality Scoring System
Multi-factor quality grading
"""

from typing import Dict
from core.config import MarketConfig


class SignalScorer:
    """
    Assigns quality grades to signals
    """
    
    def __init__(self):
        self.weights = {
            'strength': 0.30,
            'confirmations': 0.30,
            'historical': 0.20,
            'regime': 0.10,
            'volume': 0.10
        }
    
    def score(
        self,
        signal: Dict,
        historical_stats: Dict
    ) -> str:
        """
        Calculate quality grade
        
        Args:
            signal: Signal dictionary
            historical_stats: Historical performance data
            
        Returns:
            Quality grade: "A", "B", "C", or "D"
        """
        total_score = 0.0
        
        # 1. Signal Strength Component (30%)
        strength_score = signal.get('signal_strength', 0.5) * 100
        total_score += strength_score * self.weights['strength']
        
        # 2. Confirmations Component (30%)
        confirmations = signal.get('confirmations', {})
        if len(confirmations) > 0:
            conf_met = sum(1 for v in confirmations.values() if v)
            conf_pct = (conf_met / len(confirmations)) * 100
            total_score += conf_pct * self.weights['confirmations']
        
        # 3. Historical Performance Component (20%)
        win_rate = historical_stats.get('win_rate', 0.5)
        sample_size = historical_stats.get('sample_size', 0)
        
        # Penalize if insufficient historical data
        if sample_size < 30:
            historical_score = win_rate * 50  # Reduced weight
        else:
            historical_score = win_rate * 100
        
        total_score += historical_score * self.weights['historical']
        
        # 4. Market Regime Component (10%)
        regime_ok = confirmations.get('regime_ok', False) or \
                   confirmations.get('valid_session', False)
        
        regime_score = 100 if regime_ok else 0
        total_score += regime_score * self.weights['regime']
        
        # 5. Volume Component (10%)
        volume_ok = confirmations.get('volume_surge', False) or \
                   confirmations.get('volume_expansion', False) or \
                   confirmations.get('high_rvol', False)
        
        volume_score = 100 if volume_ok else 0
        total_score += volume_score * self.weights['volume']
        
        # Assign grade
        if total_score >= 80:
            return "A"
        elif total_score >= 65:
            return "B"
        elif total_score >= 50:
            return "C"
        else:
            return "D"
    
    def get_score_breakdown(
        self,
        signal: Dict,
        historical_stats: Dict
    ) -> Dict:
        """
        Get detailed score breakdown (for debugging/analysis)
        
        Returns:
            Dict with component scores
        """
        breakdown = {}
        
        # Calculate each component
        breakdown['strength'] = signal.get('signal_strength', 0.5) * 100
        
        confirmations = signal.get('confirmations', {})
        if len(confirmations) > 0:
            conf_met = sum(1 for v in confirmations.values() if v)
            breakdown['confirmations'] = (conf_met / len(confirmations)) * 100
        else:
            breakdown['confirmations'] = 0
        
        breakdown['historical'] = historical_stats.get('win_rate', 0.5) * 100
        breakdown['sample_size'] = historical_stats.get('sample_size', 0)
        
        breakdown['regime'] = 100 if confirmations.get('regime_ok', False) else 0
        breakdown['volume'] = 100 if confirmations.get('volume_surge', False) else 0
        
        # Total
        total = sum(
            breakdown.get(k.split('_')[0], 0) * v
            for k, v in self.weights.items()
        )
        
        breakdown['total'] = round(total, 2)
        breakdown['grade'] = self.score(signal, historical_stats)
        
        return breakdown
