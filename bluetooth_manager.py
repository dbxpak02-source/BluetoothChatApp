import bluetooth
import threading


class BluetoothManager:

    def __init__(self):

        self.server_socket = None
        self.client_socket = None
        self.connected = False

    def discover_devices(self):

        devices = bluetooth.discover_devices(
            duration=8,
            lookup_names=True
        )

        return devices

    def start_server(self, callback):

        self.server_socket = bluetooth.BluetoothSocket(
            bluetooth.RFCOMM
        )

        self.server_socket.bind(("", 1))

        self.server_socket.listen(1)

        print("Waiting for connection...")

        self.client_socket, address = self.server_socket.accept()

        self.connected = True

        print("Connected to", address)

        threading.Thread(
            target=self.receive_messages,
            args=(callback,),
            daemon=True
        ).start()

    def connect(self, address, callback):

        self.client_socket = bluetooth.BluetoothSocket(
            bluetooth.RFCOMM
        )

        self.client_socket.connect((address, 1))

        self.connected = True

        threading.Thread(
            target=self.receive_messages,
            args=(callback,),
            daemon=True
        ).start()

    def send(self, data):

        if self.client_socket:
            self.client_socket.send(data)

    def receive_messages(self, callback):

        while True:

            try:

                data = self.client_socket.recv(4096)

                if data:
                    callback(data)

            except:
                break

    def disconnect(self):

        self.connected = False

        if self.client_socket:
            self.client_socket.close()

        if self.server_socket:
            self.server_socket.close()