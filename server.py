# Chat server

import socket
import select
import sys

# Protocol constants
MESSAGE_SEP = (2 ** 7).to_bytes(1, byteorder="big") # Convert to exactly one byte (8 bits)
ARG_SEP     = (2 ** 7 + 1).to_bytes(1, byteorder="big")

# Sets host and port for the server
HOST = '' # receive from any interface
PORT = 10000 # access port

def start_server():
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    sock.bind((HOST, PORT))
    sock.listen(5) 
    sock.setblocking(False)

    return sock


# Returns None if the command is invalid, and a pair of a string command and a list of command arguments otherwise
def parse_message(socket):

    msg = bytes()
    while True:
        next_byte = socket.recv(1)
        if not next_byte:
            if msg == bytes(): return ("leave", [])
            else: return None

        if next_byte == MESSAGE_SEP: break
        msg += next_byte

    segments = list(map(lambda s : s.decode("ascii"), msg.split(ARG_SEP)))

    # Debugging print
    print(segments)

    return (segments[0], segments[1:])


# Takes keyword and arguments as strings and returns the bytes representation
def build_command(keyword, args):
    return keyword.encode("ascii") + ARG_SEP + ARG_SEP.join(map(lambda k : k.encode("ascii"), args)) + MESSAGE_SEP


# Returs the key associated to the socket value in connections, or None if there isn't any
def get_name_by_socket(socket, connections):
    return next((name for name, s in connections.items() if s == socket), None)


# Responds to a client request, mutating the connections dictionary and the io_devices list as appropriate.
def process_request(client_socket, connections, io_devices):

    command = parse_message(client_socket)
    if command is None: return

    keyword, args = command

    if keyword == "leave":
        # client disconnected
        client_socket.close()

        user_name = get_name_by_socket(client_socket, connections)
        io_devices.remove(client_socket)
    
        if user_name is None: return
        del connections[user_name]
        return

    elif keyword == "list_active":
        payload = build_command("active_users", connections.keys())
        client_socket.send(payload)

    elif keyword == "login":
        if len(args) == 0: return None
        name = args[0]

        if name in connections.keys():
            payload = build_command("login_response", ["fail"])
            client_socket.send(payload)
        else:
            connections[name] = client_socket
            payload = build_command("login_response", ["ok"])
            client_socket.send(payload)

    elif keyword == "tell":
        if not len(args) == 2: return
        name, msg = args[0], args[1]

        status = "fail"
        if name in connections.keys():
            sender_name = get_name_by_socket(client_socket, connections)

            # Only "authenticated" users can send messages
            if sender_name != None:
                payload = build_command("told", [sender_name, msg])
                connections[name].send(payload)
                status = "ok"

        client_socket.send(build_command("tell_response", [status]))


def main():
    listening_socket = start_server()

    # IO devices to listen to
    io_devices = [listening_socket]

    # Stores active connections
    # (name : String) -> Socket
    connections = {}

    print("Ready for connections (waiting...)")

    while True:
		# Wait for an IO event
    	devices, _, _ = select.select(io_devices, [], [])

		# Handle each event
    	for device in devices:
            if device == listening_socket:  # New connection
                client_socket, addr = listening_socket.accept()
                io_devices.append(client_socket)
                print("Connection established with: ", addr)
                continue

            # Otherwise, we have received a message from connected user
            client_socket = device
            process_request(client_socket, connections, io_devices)


if __name__ == "__main__":
    main()
