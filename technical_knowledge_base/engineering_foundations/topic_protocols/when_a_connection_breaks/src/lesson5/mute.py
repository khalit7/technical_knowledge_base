"""A program that takes every connection and never answers.  python mute.py PORT"""
import socket, sys
door, kept = socket.create_server(("0.0.0.0", int(sys.argv[1]))), []
while True: kept.append(door.accept())
