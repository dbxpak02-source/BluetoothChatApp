import tkinter as tk
from tkinter import ttk
from tkinter import filedialog
from tkinter import messagebox

import threading
import json
import os

from bluetooth_manager import BluetoothManager
from protocol import *
from file_transfer import FileTransfer


class ChatApp:

    def __init__(self, root):

        self.root = root

        self.root.title("Bluetooth Messenger")

        self.root.geometry("700x600")

        self.bluetooth = BluetoothManager()

        self.file_transfer = FileTransfer()

        self.setup_ui()

        threading.Thread(
            target=self.start_server,
            daemon=True
        ).start()

    def setup_ui(self):

        top_frame = tk.Frame(
            self.root,
            bg="#128C7E",
            height=50
        )

        top_frame.pack(fill=tk.X)

        self.status_label = tk.Label(
            top_frame,
            text="Disconnected",
            bg="#128C7E",
            fg="white",
            font=("Arial", 12, "bold")
        )

        self.status_label.pack(
            side=tk.LEFT,
            padx=10,
            pady=10
        )

        scan_button = tk.Button(
            top_frame,
            text="Scan Devices",
            command=self.scan_devices
        )

        scan_button.pack(
            side=tk.RIGHT,
            padx=10
        )

        self.devices_list = tk.Listbox(
            self.root,
            height=6
        )

        self.devices_list.pack(
            fill=tk.X,
            padx=10,
            pady=5
        )

        connect_button = tk.Button(
            self.root,
            text="Connect",
            command=self.connect_device
        )

        connect_button.pack(pady=5)

        self.chat_frame = tk.Frame(
            self.root,
            bg="#ECE5DD"
        )

        self.chat_frame.pack(
            fill=tk.BOTH,
            expand=True
        )

        self.chat_box = tk.Text(
            self.chat_frame,
            state=tk.DISABLED,
            wrap=tk.WORD,
            bg="#ECE5DD",
            font=("Arial", 11)
        )

        self.chat_box.pack(
            fill=tk.BOTH,
            expand=True,
            padx=10,
            pady=10
        )

        bottom_frame = tk.Frame(self.root)

        bottom_frame.pack(fill=tk.X)

        self.message_entry = tk.Entry(
            bottom_frame,
            font=("Arial", 12)
        )

        self.message_entry.pack(
            side=tk.LEFT,
            fill=tk.X,
            expand=True,
            padx=5,
            pady=5
        )

        send_button = tk.Button(
            bottom_frame,
            text="Send",
            command=self.send_message
        )

        send_button.pack(
            side=tk.LEFT,
            padx=5
        )

        file_button = tk.Button(
            bottom_frame,
            text="Attach File",
            command=self.send_file
        )

        file_button.pack(
            side=tk.LEFT,
            padx=5
        )

        self.progress = ttk.Progressbar(
            self.root,
            orient="horizontal",
            length=300,
            mode="determinate"
        )

        self.progress.pack(pady=10)

    def update_status(self, text):

        self.status_label.config(text=text)

    def scan_devices(self):

        self.update_status("Scanning...")

        self.devices_list.delete(0, tk.END)

        devices = self.bluetooth.discover_devices()

        for address, name in devices:

            self.devices_list.insert(
                tk.END,
                f"{name} | {address}"
            )

        self.update_status("Scan Complete")

    def connect_device(self):

        selected = self.devices_list.get(
            tk.ACTIVE
        )

        if not selected:
            return

        address = selected.split("|")[1].strip()

        try:

            self.bluetooth.connect(
                address,
                self.receive_data
            )

            self.update_status("Connected")

        except Exception as e:

            messagebox.showerror(
                "Connection Error",
                str(e)
            )

    def start_server(self):

        self.bluetooth.start_server(
            self.receive_data
        )

        self.update_status("Connected")

    def display_message(
        self,
        sender,
        message,
        side,
        timestamp
    ):

        self.chat_box.config(state=tk.NORMAL)

        if side == "right":

            self.chat_box.insert(
                tk.END,
                f"You ({timestamp}): {message}\n",
                "right"
            )

        else:

            self.chat_box.insert(
                tk.END,
                f"Peer ({timestamp}): {message}\n",
                "left"
            )

        self.chat_box.tag_configure(
            "right",
            justify="right",
            foreground="blue"
        )

        self.chat_box.tag_configure(
            "left",
            justify="left",
            foreground="green"
        )

        self.chat_box.config(
            state=tk.DISABLED
        )

        self.chat_box.see(tk.END)

    def send_message(self):

        text = self.message_entry.get()

        if text == "":
            return

        data = create_message(
            "You",
            text
        )

        self.bluetooth.send(
            data.encode()
        )

        obj = json.loads(data)

        self.display_message(
            "You",
            text,
            "right",
            obj["timestamp"]
        )

        self.message_entry.delete(0, tk.END)

    def receive_data(self, data):

        try:

            obj = json.loads(
                data.decode()
            )

            if obj["type"] == MESSAGE:

                self.display_message(
                    obj["sender"],
                    obj["text"],
                    "left",
                    obj["timestamp"]
                )

        except:
            pass

    def send_file(self):

        filepath = filedialog.askopenfilename()

        if not filepath:
            return

        filename = os.path.basename(filepath)

        filesize = os.path.getsize(filepath)

        header = create_file_header(
            filename,
            filesize
        )

        self.bluetooth.send(
            header.encode()
        )

        self.file_transfer.send_file(
            self.bluetooth.client_socket,
            filepath,
            self.update_progress
        )

        messagebox.showinfo(
            "Success",
            "File Sent"
        )

    def update_progress(self, value):

        self.progress["value"] = value

        self.root.update_idletasks()


root = tk.Tk()

app = ChatApp(root)

root.mainloop()