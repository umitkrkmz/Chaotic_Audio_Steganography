"""
Hénon Map — two-dimensional discrete-time chaotic system for keystream generation.

This module implements the Hénon map, a well-known chaotic system defined by:
    x_{k+1} = 1 - a * x_k^2 + y_k
    y_{k+1} = b * x_k

The system exhibits strong chaotic behavior for classical parameters a ≈ 1.4 and b ≈ 0.3.
It is commonly used in secure communications, pseudo-random number generation,
and cryptographic applications.

In this module:
- Parameters (a, b), initial conditions (x0, y0), and transient length are
  deterministically derived from the user's ASCII key sum.
- A warm-up phase discards initial iterations to remove key bias.
- After the transient phase, the system is iterated `n` times.
- Each iteration produces one byte of keystream mapped from the fractional
  parts of (x, y) values ∈ [0, 255].

This keystream can be used for XOR-based symmetric encryption and decryption.
"""



class Henon_Map:
    def __init__(self, x0=0.1, y0=0.3, a=1.4, b=0.3, n=100, transient=0):
        """
        Args:
            x0 (float): initial x
            y0 (float): initial y
            a (float): parameter ~1.4 in classic chaotic regime
            b (float): parameter ~0.3 in classic chaotic regime
            n (int): number of key samples to output (after transient)
            transient (int): warm‑up iterations to discard
        """
        self.x0 = x0
        self.y0 = y0
        self.a = a
        self.b = b
        self.n = n
        self.transient = transient

    # --- key-dependent parameterization ---
    def set_params_from_key(self, sum_ascii: int):
        """
        Derive (a, b), (x0, y0), and transient from the key's ASCII sum.

        Safe chaotic bands:
          a ∈ [1.3, 1.5], b ∈ [0.25, 0.35]
          x0 ∈ (0.05, 0.45), y0 ∈ (0.05, 0.45)
          transient ∈ [100, 1000]
        """
        u = (sum_ascii % 1000) / 1000.0
        v = ((sum_ascii // 3) % 1000) / 1000.0
        w = ((sum_ascii // 7) % 1000) / 1000.0

        k1 = ((sum_ascii * 13) % 1000) / 1000.0
        k2 = ((sum_ascii * 17) % 1000) / 1000.0
        self.a = 1.3 + (0.2 * k1)  # [1.3, 1.5]
        self.b = 0.25 + (0.1 * k2) # [0.25, 0.35]               
        
        self.x0 = 0.05 + 0.40 * u  # (0.05, 0.45)
        self.y0 = 0.05 + 0.40 * v  # (0.05, 0.45)
        self.transient = 100 + int(900 * w)

    def henon_map(self, x, y):
        """
        One iteration of the Hénon map.
        Returns:
            (x_next, y_next)
        """
        x_next = 1.0 - self.a * (x * x) + y
        y_next = self.b * x
        return x_next, y_next

    def generate_henon_sequence(self):
        """
        Discard `transient` steps, then output `n` byte‑mapped keys.

        Returns:
            list[int]: length‑n list with values in [0,255]
        """
        seq = []
        x, y = self.x0, self.y0

        # transient (warm‑up)
        for _ in range(self.transient):
            x, y = self.henon_map(x, y)

        # production
        for _ in range(self.n):
            x, y = self.henon_map(x, y)
            # combine fractional parts of x,y then map to [0,255]
            val = (abs(x % 1.0) * 17.0 + abs(y % 1.0) * 31.0) % 1.0
            key = int(val * 255.0)
            seq.append(key)

        return seq

    def encrypt(self, key_values, data_bytes: bytes) -> bytes:
        """XOR encryption with byte key stream."""
        encrypted_data = bytearray()
        for i in range(len(data_bytes)):
            encrypted_data.append(data_bytes[i] ^ key_values[i])
        return bytes(encrypted_data)

    def decrypt(self, key_values, encrypted_data: bytes) -> bytes:
        """XOR decryption with byte key stream."""
        decrypted_data = bytearray()
        for i in range(len(encrypted_data)):
            decrypted_data.append(encrypted_data[i] ^ key_values[i])
        return bytes(decrypted_data)