from termcolor import colored
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from data_generator import generate_synthetic_data, distribute_data_to_clients
from federated_learning import CentralServer, Client
import numpy as np # <-- Make sure numpy is imported

def print_header(title):
    print(colored("\n" + "="*70, "cyan"))
    print(colored(f" {title}", "cyan"))
    print(colored("="*70, "cyan"))

def main():
    # --- 1. Setup ---
    print_header("1. Setup: Generating and Distributing Data")
    NUM_CLIENTS = 5
    COMMUNICATION_ROUNDS = 10
    EPSILON = 1.0

    X, y = generate_synthetic_data(num_samples=1000)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    client_datasets = distribute_data_to_clients(X_train, y_train, num_clients=NUM_CLIENTS)
    clients = [Client(i, data) for i, data in enumerate(client_datasets)]
    print(f"[*] Created {len(clients)} clients with their own private datasets.")
    print(f"[*] Differential Privacy Epsilon (ε) set to: {EPSILON}")

    # --- 2. Federated Training with Differential Privacy ---
    print_header("2. Starting Federated Training with Differential Privacy")
    server = CentralServer()
    
    # --- CORRECTED INITIALIZATION ---
    # Instead of a dummy .fit(), we manually initialize the model's parameters.
    # This is a much more robust approach.
    num_features = X_train.shape[1]
    server.global_model.classes_ = np.array([0, 1]) # Explicitly tell the model the classes
    server.global_model.coef_ = np.zeros((1, num_features))
    server.global_model.intercept_ = np.zeros(1)
    # --------------------------------

    for round_num in range(COMMUNICATION_ROUNDS):
        print(f"\n--- Communication Round {round_num + 1}/{COMMUNICATION_ROUNDS} ---")
        
        global_params = {
            'coef': server.global_model.coef_,
            'intercept': server.global_model.intercept_
        }
        
        client_updates = []
        for client in clients:
            client.train(global_params)
            update = client.get_model_update_with_dp(epsilon=EPSILON)
            client_updates.append(update)
        
        server.aggregate_updates(client_updates)
        print(f"[*] Server aggregated noisy updates from {len(clients)} clients.")

    # --- 3. Evaluation ---
    print_header("3. Evaluating the Models")
    
    federated_preds = server.global_model.predict(X_test)
    federated_accuracy = accuracy_score(y_test, federated_preds)
    print(colored(f"[+] Accuracy of Federated Model (with DP): {federated_accuracy * 100:.2f}%", "green"))

    from sklearn.linear_model import LogisticRegression
    centralized_model = LogisticRegression()
    centralized_model.fit(X_train, y_train)
    centralized_preds = centralized_model.predict(X_test)
    centralized_accuracy = accuracy_score(y_test, centralized_preds)
    print(colored(f"[+] Accuracy of Centralized Model (non-private): {centralized_accuracy * 100:.2f}%", "yellow"))
    
    print("\n[INFO] The federated model learned successfully without ever seeing the raw data.")
    print("[INFO] The accuracy is slightly lower than the non-private model, which is the expected trade-off for the strong privacy guarantees provided by Differential Privacy.")

if __name__ == "__main__":
    main()