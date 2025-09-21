import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
import joblib
from termcolor import colored

def train_model():
    """
    Loads data, trains a RandomForest model, and saves it to disk.
    """
    print(colored("[*] Starting model training...", "cyan"))
    
    # Load the dataset
    try:
        df = pd.read_csv('AI-Intrusion-Detection/data/network_traffic_dataset.csv')
    except FileNotFoundError:
        print(colored("Error: 'data/network_traffic_dataset.csv' not found.", "red"))
        return

    # Pre-processing: Convert categorical features to numerical using one-hot encoding
    # This is a crucial step for most machine learning models
    features = pd.get_dummies(df.drop('label', axis=1))
    labels = df['label']

    # Split data into training and testing sets
    X_train, X_test, y_train, y_test = train_test_split(
        features, labels, test_size=0.3, random_state=42
    )

    # Initialize and train the RandomForestClassifier
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    # Evaluate the model
    predictions = model.predict(X_test)
    accuracy = accuracy_score(y_test, predictions)
    print(colored(f"[+] Model trained with an accuracy of: {accuracy * 100:.2f}%", "green"))

    # Save the trained model and the columns used for training
    joblib.dump(model, 'ids_model.joblib')
    joblib.dump(features.columns, 'model_columns.joblib')
    print(colored("[+] Model and column data saved to 'ids_model.joblib' and 'model_columns.joblib'", "green"))

if __name__ == '__main__':
    train_model()