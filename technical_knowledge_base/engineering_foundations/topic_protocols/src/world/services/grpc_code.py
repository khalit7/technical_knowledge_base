"""Generates the Python code of chat.proto and imports it: from grpc_code import pb, rpc"""
import os, sys
D = f'/run/world/state/gen{os.getpid()}'; os.makedirs(D, exist_ok=True)
from grpc_tools import protoc
H = os.path.dirname(os.path.realpath(__file__))
assert protoc.main(['', f'-I{H}', f'--python_out={D}', f'--grpc_python_out={D}', H + '/chat.proto']) == 0
sys.path.insert(0, D)
import chat_pb2 as pb, chat_pb2_grpc as rpc
