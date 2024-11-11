# import base64
# import hashlib
# from typing import Tuple
#
# from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
#
#
# def encrypt_string(plaintext) -> Tuple[bytes, bytes, str]:
#     cipher = Cipher(
#         algorithms.AES(key=generate_byte_string(size=16, string=plaintext)),
#         modes.GCM(initialization_vector=generate_byte_string(size=32, string=plaintext)),
#     )
#     encryptor = cipher.encryptor()
#     ciphertext = encryptor.update(plaintext.encode()) + encryptor.finalize()
#     ciphertext_base64 = base64.b64encode(ciphertext).decode()
#     return ciphertext, encryptor.tag, ciphertext_base64
#
#
# # noinspection PyMethodMayBeStatic
# def generate_byte_string(size: int, string: str):
#     input_bytes = string.encode("utf-8")
#     # Calculate the SHA-256 hash of the input bytes
#     sha256_hash = hashlib.sha256(input_bytes).digest()
#     # Take the first n bytes of the SHA-256 hash as the IV
#     return sha256_hash[:size]
