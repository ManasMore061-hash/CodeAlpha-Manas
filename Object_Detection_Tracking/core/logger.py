import datetime
import pandas as pd
from typing import List, Dict, Any

class SystemEventLogger:
    """
    Maintains a list of chronological tracking events (entrances, exits, intrusions).
    """
    def __init__(self) -> None:
        self.events: List[Dict[str, Any]] = []

    def log_event(self, event_type: str, message: str) -> None:
        """
        Adds a new event log entry with a timestamp.
        """
        timestamp = datetime.datetime.now()
        log_entry = {
            "timestamp": timestamp.strftime("%H:%M:%S"),
            "type": event_type,
            "message": message
        }
        self.events.insert(0, log_entry)  # Insert at the beginning (newest first)
        
        # Cap log history length (max 100 entries)
        if len(self.events) > 100:
            self.events.pop()

    def get_events_dataframe(self) -> pd.DataFrame:
        """
        Returns the events as a formatted Pandas DataFrame.
        """
        if not self.events:
            return pd.DataFrame(columns=["timestamp", "type", "message"])
        return pd.DataFrame(self.events)
