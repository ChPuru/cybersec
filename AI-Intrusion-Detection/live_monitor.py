import pandas as pd
import joblib
from termcolor import colored

class LiveMonitor:
    def __init__(self, model_path='ids_model.joblib', columns_path='model_columns.joblib'):
        try:
            self.model = joblib.load(model_path)
            self.model_columns = joblib.load(columns_path)
        except FileNotFoundError:
            print(colored("Error: Model or column file not found. Please train the model first.", "red"))
            self.model = None

    def predict_traffic(self, data_point: dict):
        """
        Predicts if a single data point represents malicious or benign traffic.
        """
        if not self.model:
            return "Model not loaded"

        # Convert the new data point into a pandas DataFrame
        df = pd.DataFrame([data_point])
        
        # Pre-process the data point: one-hot encode categorical features
        df_processed = pd.get_dummies(df)
        
        # Align the columns of the new data with the columns used for training
        # This ensures the model receives the exact same feature structure
        df_aligned = df_processed.reindex(columns=self.model_columns, fill_value=0)
        
        # Make a prediction
        prediction = self.model.predict(df_aligned)
        proba = self.model.predict_proba(df_aligned)
        
        return prediction[0], proba[0]