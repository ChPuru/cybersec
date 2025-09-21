import numpy as np
from sklearn.model_selection import train_test_split

def generate_synthetic_data(num_samples=1000, num_features=2):
    """Generates synthetic data for a binary classification task."""
    X, y = np.random.rand(num_samples, num_features), np.random.randint(0, 2, num_samples)
    return X, y

def distribute_data_to_clients(X, y, num_clients=5):
    """Splits the data and distributes it among clients."""
    # Create a list of datasets, one for each client
    client_data = []
    # Simple non-IID distribution: give each client a slice of the data
    samples_per_client = len(X) // num_clients
    for i in range(num_clients):
        start = i * samples_per_client
        end = (i + 1) * samples_per_client
        client_data.append((X[start:end], y[start:end]))
    return client_data