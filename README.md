# PGP Email Security

PGP Email Security is a two-person project developed as part of the Data Security course at the University of Belgrade, School of Electrical Engineering.

The project focuses on implementing the main concepts of the PGP (Pretty Good Privacy) scheme for secure message exchange. The application provides a graphical user interface for managing cryptographic keys and securely sending and receiving messages.

## Features

- RSA key pair generation and management
- Public and private key rings
- Import and export of cryptographic keys
- Message encryption and decryption
- Digital signing and signature verification
- Hybrid encryption using symmetric and asymmetric cryptography
- AES-128 and TripleDES symmetric encryption
- RSA-based session key encryption
- SHA-1 hashing
- Message compression
- Radix-64 encoding
- Graphical user interface for key and message management
- Error handling for unsuccessful decryption and signature verification

## Security Approach

The application uses a hybrid encryption approach. Messages can be encrypted using AES-128 or TripleDES with a randomly generated session key, while the session key is encrypted using the recipient's RSA public key.

Digital signatures provide message authenticity and allow the recipient to verify the sender and message integrity.

## Technologies

- Python
- RSA
- AES-128
- TripleDES
- SHA-1
- PGP concepts
- Python `cryptography` library

## Project Structure

The application is divided into modules responsible for different parts of the PGP workflow:

- `main.py` - application entry point
- `gui.py` - graphical user interface
- `rsa_keys.py` - RSA key management
- `encryption.py` - message and session-key encryption
- `decryption.py` - message decryption
- `signing.py` - digital signatures and signature verification
- `compression.py` - message compression
- `import_export.py` - key import and export
- `forming_pgp.py` - creation of PGP message structures
- `receiving_pgp.py` - processing received PGP messages

## Project Information

- Two-person university project
- Course: Data Security
- University of Belgrade, School of Electrical Engineering
