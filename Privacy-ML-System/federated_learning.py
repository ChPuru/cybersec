import numpy as np
from sklearn.linear_model import LogisticRegression

class CentralServer:
    def __init__(self):
        # Initialize a global model with default parameters
        self.global_model = LogisticRegression(warm_start=True, max_iter=1)

    def aggregate_updates(self, client_updates: list):
        """Averages the model updates from clients (Federated Averaging)."""
        num_clients = len(client_updates)
        if num_clients == 0:
            return

        # Average the coefficients (weights)
        avg_coef = np.mean([update.coef_ for update in client_updates], axis=0)
        
        # Average the intercept
        avg_intercept = np.mean([update.intercept_ for update in client_updates], axis=0)

        # Update the global model
        self.global_model.coef_ = avg_coef
        self.global_model.intercept_ = avg_intercept

class Client:
    def __init__(self, client_id: int, local_data):
        self.client_id = client_id
        self.X_train, self.y_train = local_data
        self.local_model = LogisticRegression(warm_start=True, max_iter=1)

    def train(self, global_model_params):
        """Trains the local model on local data."""
        # Set the local model's parameters to the global model's parameters
        self.local_model.coef_ = global_model_params['coef']
        self.local_model.intercept_ = global_model_params['intercept']
        
        # Train for a few local epochs
        self.local_model.fit(self.X_train, self.y_train)

    def get_model_update_with_dp(self, epsilon: float):
        """
        Calculates the model update and adds differential privacy noise.
        """
        # For simplicity, we return the entire model, but in a real system,
        # you would often send the *difference* (gradient).
        noisy_model = self.local_model
        
        # --- Differential Privacy: Laplace Mechanism ---
        # 1. Define sensitivity (how much one sample can change the model).
        # This is a complex topic; we'll use a simplified, fixed value.
        sensitivity = 1.0 
        
        # 2. Calculate the scale of the noise
        scale = sensitivity / epsilon
        
        # 3. Add Laplace noise to the model parameters
        noisy_model.coef_ += np.random.laplace(0, scale, noisy_model.coef_.shape)
        noisy_model.intercept_ += np.random.laplace(0, scale, noisy_model.intercept_.shape)
        
        return noisy_model