import os

CHUNK_SIZE = 1024


class FileTransfer:

    def send_file(self, socket, filepath, progress_callback=None):

        filesize = os.path.getsize(filepath)

        sent = 0

        with open(filepath, "rb") as file:

            while True:

                chunk = file.read(CHUNK_SIZE)

                if not chunk:
                    break

                socket.send(chunk)

                sent += len(chunk)

                progress = int((sent / filesize) * 100)

                if progress_callback:
                    progress_callback(progress)

    def receive_file(
        self,
        socket,
        filename,
        filesize,
        progress_callback=None
    ):

        received = 0

        with open(
            "received_files/" + filename,
            "wb"
        ) as file:

            while received < filesize:

                chunk = socket.recv(CHUNK_SIZE)

                file.write(chunk)

                received += len(chunk)

                progress = int(
                    (received / filesize) * 100
                )

                if progress_callback:
                    progress_callback(progress)