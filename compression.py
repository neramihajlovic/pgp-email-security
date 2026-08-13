import zlib

def compress_message_to_hex(message):
    message_bytes = message.encode("utf-8")
    compressed_bytes = zlib.compress(message_bytes)
    compressed_hex = compressed_bytes.hex()
    return compressed_hex


def decompress_message_from_hex(compressed_hex):
    compressed_bytes = bytes.fromhex(compressed_hex)
    message_bytes = zlib.decompress(compressed_bytes)
    message = message_bytes.decode("utf-8")
    return message