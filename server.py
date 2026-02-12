import socket
import os

HOST = '0.0.0.0'   # Listen on all interfaces
PORT = 5001
BUFFER_SIZE = 4096

# Create server storage folder if not exists
if not os.path.exists("server_files"):
    os.makedirs("server_files")

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen(5)

print(f"[SERVER STARTED] Listening on port {PORT}...")

while True:
    client_socket, addr = server.accept()
    print(f"[CONNECTED] {addr}")

    while True:
        command = client_socket.recv(BUFFER_SIZE).decode()

        if not command:
            break

        print(f"[COMMAND RECEIVED] {command}")

        # ========== LIST FILES ==========
        if command == "LIST":
            files = os.listdir("server_files")
            file_list = "\n".join(files)
            client_socket.send(file_list.encode())

        # ========== UPLOAD ==========
        elif command.startswith("UPLOAD"):
            filename = command.split()[1]
            filepath = os.path.join("server_files", filename)

            with open(filepath, "wb") as f:
                while True:
                    data = client_socket.recv(BUFFER_SIZE)
                    if data.endswith(b"<END>"):
                        f.write(data[:-5])
                        break
                    f.write(data)

            print(f"[FILE RECEIVED] {filename}")

        # ========== DOWNLOAD ==========
        elif command.startswith("DOWNLOAD"):
            filename = command.split()[1]
            filepath = os.path.join("server_files", filename)

            if os.path.exists(filepath):
                with open(filepath, "rb") as f:
                    while True:
                        bytes_read = f.read(BUFFER_SIZE)
                        if not bytes_read:
                            break
                        client_socket.send(bytes_read)

                client_socket.send(b"<END>")
            else:
                client_socket.send(b"FILE_NOT_FOUND")

    client_socket.close()
