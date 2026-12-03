from config import SETTINGS

class RiskManager:
    def target_weight(self, signal: int) -> float:
        return max(-SETTINGS.max_position_weight, min(SETTINGS.max_position_weight, float(signal) * SETTINGS.max_position_weight))
