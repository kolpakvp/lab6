import ssl
import socket
import hashlib
import logging
from datetime import datetime

logging.basicConfig(
    filename="logs/server.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

HOST = "127.0.0.1"
PORT = 8443

VALID_LOGIN = "admin"
VALID_PASSWORD = "password123"

context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
context.load_cert_chain(
    certfile="certs/server.crt",
    keyfile="certs/server.key"
)

with socket.socket(socket.AF_INET, socket.SOCK_STREAM, 0) as sock:
    sock.bind((HOST, PORT))
    sock.listen(5)

    logging.info("TLS сервер запущено")

    with context.wrap_socket(sock, server_side=True) as ssock:
        conn, addr = ssock.accept()
        logging.info(f"Підключення від {addr}")

        try:
            data = conn.recv(1024).decode()
            login, password, message, received_hash = data.split("|")

            if login != VALID_LOGIN or password != VALID_PASSWORD:
                logging.warning("Невдала автентифікація")
                conn.send(b"AUTH_FAILED")
            else:
                calculated_hash = hashlib.sha256(message.encode()).hexdigest()

                if calculated_hash == received_hash:
                    logging.info("Успішна автентифікація та перевірка цілісності")
                    conn.send(b"SUCCESS")
                else:
                    logging.warning("Помилка цілісності даних")
                    conn.send(b"HASH_ERROR")

        except Exception as e:
            logging.error(f"Помилка: {e}")

        conn.close()
