# cipher_improved.py
import os
from Crypto.Cipher import AES
from Crypto.Protocol.KDF import PBKDF2
from Crypto.Random import get_random_bytes
from Crypto.Hash import SHA256

# constants for our file format
SALT_SIZE = 16
NONCE_SIZE = 12
TAG_SIZE = 16
CHUNK_SIZE = 65536  # read the file in 64kb chunks
KEY_SIZE = 32  # 32 bytes for a 256-bit key
PBKDF2_ITERATIONS = 480000  # how many times to run pbkdf2, higher is safer

def derive_key(password: str, salt: bytes) -> bytes:
    # derives a 256-bit key from a password and salt using pbkdf2
    password_bytes = password.encode('utf-8')
    return PBKDF2(password_bytes, salt, dkLen=KEY_SIZE, count=PBKDF2_ITERATIONS, hmac_hash_module=SHA256)

def encrypt_file(password: str, input_filename: str, output_filename: str) -> bool:
    # encrypts a file using a password with aes-256-gcm
    # returns true on success, false on failure
    salt = get_random_bytes(SALT_SIZE)
    key = derive_key(password, salt)

    nonce = get_random_bytes(NONCE_SIZE)
    cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)

    try:
        with open(input_filename, 'rb') as f_in, open(output_filename, 'wb') as f_out:
            # write the salt and nonce to the start of the output file
            f_out.write(salt)
            f_out.write(nonce)

            while True:
                chunk = f_in.read(CHUNK_SIZE)
                if not chunk:
                    break
                encrypted_chunk = cipher.encrypt(chunk)
                f_out.write(encrypted_chunk)

            # get the authentication tag and write it to the end
            tag = cipher.digest()
            f_out.write(tag)

        print(f" Encryption successful: '{input_filename}' -> '{output_filename}'")
        return True

    except FileNotFoundError:
        print(f" Error: Input file not found at '{input_filename}'")
        return False
    except Exception as e:
        print(f" An unexpected error occurred during encryption: {e}")
        return False

def decrypt_file(password: str, input_filename: str, output_filename: str) -> bool:
    # decrypts a file using a password with aes-256-gcm
    # returns true on success, false on failure
    try:
        with open(input_filename, 'rb') as f_in:
            # read the salt and nonce from the start of the file
            salt = f_in.read(SALT_SIZE)
            nonce = f_in.read(NONCE_SIZE)
            key = derive_key(password, salt)

            # figure out where the tag is at the end of the file
            file_size = os.path.getsize(input_filename)
            tag_position = file_size - TAG_SIZE

            if tag_position < SALT_SIZE + NONCE_SIZE:
                raise ValueError("encrypted file is too short.")

            # read the tag from the end
            f_in.seek(tag_position)
            tag = f_in.read(TAG_SIZE)

            cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)

            # go back to the start of the encrypted data
            f_in.seek(SALT_SIZE + NONCE_SIZE)

            with open(output_filename, 'wb') as f_out:
                # figure out how many encrypted bytes we need to read
                bytes_remaining = tag_position - (SALT_SIZE + NONCE_SIZE)
                while bytes_remaining > 0:
                    chunk_size_to_read = min(CHUNK_SIZE, bytes_remaining)
                    chunk = f_in.read(chunk_size_to_read)
                    decrypted_chunk = cipher.decrypt(chunk)
                    f_out.write(decrypted_chunk)
                    bytes_remaining -= len(chunk)

            # verify the tag to make sure the file wasn't tampered with
            cipher.verify(tag)

        print(f" Decryption successful: '{input_filename}' -> '{output_filename}'")
        return True
    except (ValueError, KeyError):
        print(f" Decryption failed. the file may be corrupt or the password is wrong.")
        # if decryption fails, delete the partially created output file
        if os.path.exists(output_filename):
            os.remove(output_filename)
        return False
    except FileNotFoundError:
        print(f" Error: Input file not found at '{input_filename}'")
        return False
    except Exception as e:
        print(f" An unexpected error occurred during decryption: {e}")
        if os.path.exists(output_filename):
            os.remove(output_filename)
        return False