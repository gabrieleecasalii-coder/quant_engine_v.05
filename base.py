from abc import ABC, abstractmethod
import pandas as pd

class Strategy(ABC):
    name = "base"

    @abstractmethod
    def signal(self, frame: pd.DataFrame) -> pd.Series:
        """Return a position signal in {-1, 0, 1}, indexed by bar."""
        raise NotImplementedError
