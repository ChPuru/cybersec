import pandas as pd
import re
from sklearn.ensemble import IsolationForest

class ThreatHunter:
    def __init__(self, log_file_path: str):
        self.log_file_path = log_file_path
        self.log_df = None

    def _parse_log_line(self, line: str):
        """Parses a single log line using regex."""
        # Regex to capture common log format fields
        pattern = re.compile(
            r'(?P<ip>\S+) - - \[(?P<timestamp>.*?)\] "(?P<request>.*?)" (?P<status>\d{3}) (?P<size>\S+) "(?P<referrer>.*?)" "(?P<user_agent>.*?)"'
        )
        match = pattern.match(line)
        if match:
            return match.groupdict()
        return None

    def load_and_parse_logs(self):
        """Loads the log file and parses it into a pandas DataFrame."""
        with open(self.log_file_path, 'r') as f:
            lines = f.readlines()
        
        parsed_data = [self._parse_log_line(line) for line in lines]
        self.log_df = pd.DataFrame([data for data in parsed_data if data is not None])
        self.log_df['original_log'] = lines # Keep original log for reporting

    def feature_engineer(self):
        """
        Converts raw log data into numerical features for the model.
        This is a critical step for machine learning.
        """
        # Feature 1: Length of the request path
        self.log_df['request_length'] = self.log_df['request'].str.len()
        
        # Feature 2: Frequency of the source IP
        self.log_df['ip_frequency'] = self.log_df['ip'].map(self.log_df['ip'].value_counts())
        
        # Feature 3: Frequency of the user agent
        self.log_df['user_agent_frequency'] = self.log_df['user_agent'].map(self.log_df['user_agent'].value_counts())

        # Feature 4: Convert status to integer
        self.log_df['status'] = self.log_df['status'].astype(int)

        # Select features for the model
        features = self.log_df[['request_length', 'ip_frequency', 'user_agent_frequency', 'status']]
        return features

    def detect_anomalies(self, features):
        """
        Uses an Isolation Forest model to find anomalies in the feature set.
        """
        # The "contamination" parameter is our sensitivity. 0.1 means we expect about 10% of our data to be anomalous.
        model = IsolationForest(contamination=0.1, random_state=42)
        model.fit(features)
        
        # predict returns -1 for anomalies and 1 for inliers.
        predictions = model.predict(features)
        self.log_df['anomaly'] = predictions
        
        # Filter for anomalies
        anomalies = self.log_df[self.log_df['anomaly'] == -1]
        return anomalies

    def run(self):
        """Orchestrates the entire threat hunting process."""
        print(f"[*] Loading and parsing log file: {self.log_file_path}")
        self.load_and_parse_logs()
        
        print("[*] Engineering features from log data...")
        features = self.feature_engineer()
        
        print("[*] Running anomaly detection model...")
        anomalies = self.detect_anomalies(features)
        
        return anomalies