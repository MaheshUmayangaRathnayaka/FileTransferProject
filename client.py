import socket
import os

SERVER_IP = input("Enter Server IP: ")
PORT = 5001
BUFFER_SIZE = 4096

# Create client folder
if not os.path.exists("client_files"):
    os.makedirs("client_files")

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect((SERVER_IP, PORT))

print("[CONNECTED TO SERVER]")

while True:
    print("\n1. List Files")
    print("2. Upload File")
    print("3. Download File")
    print("4. Exit")

    choice = input("Select option: ")

    # ========== LIST ==========
    if choice == "1":
        client.send("LIST".encode())
        files = client.recv(BUFFER_SIZE).decode()
        print("\nAvailable files on server:")
        print(files)

    # ========== UPLOAD ==========
    elif choice == "2":
        filename = input("Enter filename to upload: ")
        filepath = os.path.join("client_files", filename)

        if os.path.exists(filepath):
            client.send(f"UPLOAD {filename}".encode())

            with open(filepath, "rb") as f:
                while True:
                    bytes_read = f.read(BUFFER_SIZE)
                    if not bytes_read:
                        break
                    client.send(bytes_read)

            client.send(b"<END>")
            print("File uploaded successfully.")
        else:
            print("File does not exist in client_files folder.")

    # ========== DOWNLOAD ==========
    elif choice == "3":
        filename = input("Enter filename to download: ")
        client.send(f"DOWNLOAD {filename}".encode())

        filepath = os.path.join("client_files", filename)

        with open(filepath, "wb") as f:
            while True:
                data = client.recv(BUFFER_SIZE)
                if data.endswith(b"<END>"):
                    f.write(data[:-5])
                    break
                elif data == b"FILE_NOT_FOUND":
                    print("File not found on server.")
                    break
                f.write(data)

        print("Download complete.")

    elif choice == "4":
        break

client.close()
