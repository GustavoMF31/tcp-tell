import socket

address = ('localhost', 10000)
client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

# Protocol constants
MESSAGE_SEP = (2 ** 7).to_bytes(1, byteorder="big") # Convert to exactly one byte (8 bits)
ARG_SEP     = (2 ** 7 + 1).to_bytes(1, byteorder="big")

print("Requesting connection...")
client.connect(address)
print("Connected")

def rcv_msg(conn):
    msg = bytes()
    while True:
        byte = conn.recv(1)
        if byte == MESSAGE_SEP: break
        msg += byte

    return " ".join(map(lambda k : k.decode("ascii"), msg.split(ARG_SEP)))


if __name__ == "__main__":

    while True:
        msg = input(">> ")

        if msg == "read":
            print(rcv_msg(client))
        else:
            # Use spaces as a human readable argument separator
            pieces = msg.split(" ")
            msg = ARG_SEP.join(map(lambda arg : arg.encode("ascii"), pieces)) + MESSAGE_SEP

            client.send(msg)
