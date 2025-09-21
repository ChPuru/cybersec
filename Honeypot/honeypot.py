import socket
import threading
import logging
from datetime import datetime

class Honeypot:
    def __init__(self, config: dict):
        self.config = config
        self.sockets = []
        self.setup_logging()

    def setup_logging(self):
        """Configures the logger to write to a file."""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(message)s',
            filename='honeypot.log',
            filemode='a'
        )
        # Also add a handler to print to console
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(logging.Formatter('%(asctime)s - %(message)s'))
        logging.getLogger().addHandler(console_handler)

    def handle_connection(self, client_socket: socket.socket, client_address: tuple, port: int, banner: str):
        """
        Handles an incoming connection, logs it, sends a fake banner, and closes.
        """
        ip, _ = client_address
        log_message = f"Connection from {ip} to port {port}"
        logging.info(log_message)

        try:
            # Send the fake banner to the attacker
            client_socket.send(banner.encode('utf-8'))

            # Listen for any data the attacker sends
            client_socket.settimeout(3.0) # Wait for 3 seconds for data
            data = client_socket.recv(1024)
            if data:
                # Log the received data, being careful with non-printable characters
                try:
                    decoded_data = data.decode('utf-8').strip()
                    log_message = f"Data received from {ip} on port {port}: {decoded_data}"
                except UnicodeDecodeError:
                    log_message = f"Binary data received from {ip} on port {port}: {data.hex()}"
                logging.info(log_message)

        except socket.timeout:
            # No data received, which is fine
            pass
        except Exception as e:
            logging.error(f"Error handling connection from {ip}: {e}")
        finally:
            client_socket.close()

    def start_listener(self, port: int, banner: str):
        """
        Creates and starts a listener on a specific port.
        """
        try:
            server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            server.bind(('0.0.0.0', port))
            server.listen(5)
            self.sockets.append(server)
            logging.info(f"Honeypot listening on port {port}...")

            while True:
                client_socket, client_address = server.accept()
                # Create a new thread to handle this connection
                handler_thread = threading.Thread(
                    target=self.handle_connection,
                    args=(client_socket, client_address, port, banner)
                )
                handler_thread.start()
        except OSError as e:
            logging.error(f"Could not bind to port {port}: {e}. (Hint: You may need to run as root for ports < 1024).")
        except Exception as e:
            logging.error(f"An error occurred on port {port}: {e}")

    def run(self):
        """
        Starts a listener thread for each port defined in the config.
        """
        threads = []
        for port_str, banner in self.config.get("ports", {}).items():
            port = int(port_str)
            thread = threading.Thread(target=self.start_listener, args=(port, banner))
            thread.daemon = True # Allows main thread to exit even if these threads are running
            threads.append(thread)
            thread.start()

        # Keep the main thread alive to listen for KeyboardInterrupt
        try:
            while True:
                pass
        except KeyboardInterrupt:
            logging.info("\nShutting down honeypot.")
            for s in self.sockets:
                s.close()