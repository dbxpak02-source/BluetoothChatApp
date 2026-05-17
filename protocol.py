import json
import time

MESSAGE = "MESSAGE"
FILE = "FILE"
RECEIPT = "RECEIPT"


def create_message(sender, text):

    data = {
        "type": MESSAGE,
        "sender": sender,
        "text": text,
        "timestamp": time.strftime("%H:%M")
    }

    return json.dumps(data)


def create_receipt(message_id):

    data = {
        "type": RECEIPT,
        "message_id": message_id
    }

    return json.dumps(data)


def create_file_header(filename, filesize):

    data = {
        "type": FILE,
        "filename": filename,
        "filesize": filesize
    }

    return json.dumps(data)