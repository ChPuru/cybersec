import json
from honeypot import Honeypot

def main():
    """
    Loads configuration and starts the honeypot.
    """
    try:
        with open('config.json', 'r') as f:
            config = json.load(f)
    except FileNotFoundError:
        print("Error: config.json not found. Please create it.")
        return
    except json.JSONDecodeError:
        print("Error: Could not decode config.json. Please check its format.")
        return

    honeypot = Honeypot(config)
    honeypot.run()

if __name__ == "__main__":
    main()