"""
Chebyshev Map — chaotic map used for keystream generation in cryptography.

This module implements the Chebyshev map of degree `n`, defined as:
    x_{k+1} = cos(n * arccos(x_k)),  where x_k ∈ [–1, 1], n ≥ 2

The map exhibits chaotic behavior for suitable values of `n` and is used
to generate pseudo-random byte sequences for XOR-based encryption.

Parameters are derived from a user-provided key:
- `x0`          : Initial condition in (–0.95, 0.95) to avoid boundary artifacts
- `n`           : Degree of the Chebyshev polynomial (typically 2 ≤ n ≤ 5)
- `transient`   : Number of initial iterations discarded to eliminate correlation

The final keystream consists of `length` iterations after discarding the transient,
with each value mapped from [–1, 1] to byte range [0, 255].

Typical usage:
- Generate a chaotic keystream from a key
- Use the keystream for symmetric XOR encryption or decryption
"""



from math import acos, cos

class Chebyshev_Map:
    def __init__(self, x0=0.5, n=3, length=100, transient=0):
        self.x0 = x0
        self.n = n
        self.length = length
        self.transient = transient

    # preferred one‑shot key‑dependent parameterization
    def set_params_from_key(self, sum_ascii: int):
        """
        Derive n, x0, and transient from the key's ASCII sum.
        n ∈ [2,5], x0 ∈ (-0.95, 0.95), transient ∈ [100, 1000]
        """
        min_val, max_val = 300, 1000
        s = max(min(sum_ascii, max_val), min_val)
        
        self.n = 2.0 + ((s - min_val) / (max_val - min_val)) * 3.0
        
        u = (sum_ascii % 1000) / 1000.0
        v = ((sum_ascii // 3) % 1000) / 1000.0

        # initial condition away from ±1 (avoid arccos flat spots)
        self.x0 = -0.95 + 1.9 * u          # (-0.95, 0.95)
        # warm‑up length
        self.transient = 100 + int(900 * v)  # 100..1000

    def chebyshev_map(self, x):
        """One iteration: x_{k+1} = cos(n * arccos(x_k))."""
        # clamp to valid domain for acos due to numeric drift
        if x < -1.0: x = -1.0
        if x >  1.0: x =  1.0
        return cos(self.n * acos(x))

    def generate_sequence(self):
        """
        Discard `transient` steps, then output `length` bytes (0..255).
        """
        x = self.x0

        # transient warm‑up
        for _ in range(self.transient):
            x = self.chebyshev_map(x)

        seq = []
        for _ in range(self.length):
            # map current x (in [-1,1]) to byte before next iteration
            normalized = int((max(-1.0, min(1.0, x)) + 1.0) * 127.5)  # [-1,1] → [0,255]
            seq.append(normalized)
            x = self.chebyshev_map(x)
        return seq

    def encrypt(self, key_values, data_bytes: bytes) -> bytes:
        """XOR encryption with byte key stream."""
        encrypted_data = bytearray()
        for i in range(len(data_bytes)):
            encrypted_data.append(data_bytes[i] ^ key_values[i])
        return bytes(encrypted_data)
    
    
    def decrypt(self, key_values, encrypted_data: bytes) -> bytes:
        """XOR decryption with byte key stream."""
        # XOR simetrik olduğu için şifreleme ile aynıdır
        decrypted_data = bytearray()
        for i in range(len(encrypted_data)):
            decrypted_data.append(encrypted_data[i] ^ key_values[i])
        return bytes(decrypted_data)
