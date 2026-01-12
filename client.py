import ssl
import socket
import hashlib

HOST = "127.0.0.1"
PORT = 8443

login = "admin"
password = "wrongpassw"
message = "Тестове захищене повідомлення"

message_hash = hashlib.sha256(message.encode()).hexdigest()

data = f"{login}|{password}|{message}|{message_hash}"

context = ssl.create_default_context()
context.check_hostname = False
context.verify_mode = ssl.CERT_NONE

with socket.create_connection((HOST, PORT)) as sock:
    with context.wrap_socket(sock, server_hostname=HOST) as ssock:
        print("Захищене TLS-з'єднання встановлено")
        print("Протокол:", ssock.version())
        print("Шифр:", ssock.cipher())

        ssock.send(data.encode())
        response = ssock.recv(1024).decode()
        print("Відповідь сервера:", response)
