"""
Logistic Map — one-dimensional chaotic map for keystream generation.

This module implements the logistic map defined by the recurrence relation:
    x_{k+1} = r * x_k * (1 - x_k)

The map exhibits chaotic behavior for r in approximately [3.57, 4.0],
making it suitable for cryptographic applications such as pseudo-random
keystream generation.

In this implementation:
- The control parameter `r`, initial condition `x0`, and transient length
  are deterministically derived from the user key's ASCII sum.
- The map is iterated after discarding a warm-up (transient) phase to
  decorrelate the initial state.
- The resulting values are scaled to the byte range [0, 255] and used for
  XOR-based symmetric encryption and decryption.

Typical usage includes generating a chaotic keystream that can be used
to securely encrypt or decrypt textual or binary data.
"""



class Logistic_Map:
    def __init__(self, r=4.0, x0=0.5, iteration=10000, transient=0):
        """
        Args:
            r (float): growth rate, typically in (0,4], chaos ~[3.57, 4]
            x0 (float): initial state in (0,1)
            iteration (int): number of samples to output (after transient)
            transient (int): warm-up iterations to discard
        """
        self.r = r
        self.x0 = x0
        self.iteration = iteration
        self.transient = transient

    # --- key-dependent parameterization ---
    def set_params_from_key(self, sum_ascii: int):
        """
        Derive x0 and transient from the key's ASCII sum.
        x0 ∈ (0.05, 0.95), transient ∈ [100, 1000]
        r ∈ [3.57, 4.0]
        """
        u = (sum_ascii % 1000) / 1000.0
        v = ((sum_ascii // 3) % 1000) / 1000.0
        w = ((sum_ascii // 7) % 1000) / 1000.0

        self.x0 = 0.05 + 0.90 * v           # (0.05, 0.95)
        self.transient = 100 + int(900 * w) # 100..1000
        
        self.r = 3.57 + (0.43 * u)          # [3.57, 4.00]

    def formule(self, x):
        """One iteration of the logistic map."""
        return self.r * x * (1.0 - x)

    def execute(self):
        """
        Run transient warm-up, then produce `iteration` samples.
        Returns:
            list[float]: values in ~[0,1]
        """
        x = self.x0

        # transient (discard)
        for _ in range(self.transient):
            x = self.formule(x)

        # production
        xs = []
        for _ in range(self.iteration):
            x = self.formule(x)
            xs.append(x)
        return xs

    def normalize_r(self, value):
        """Map [0,4000] → [3.57, 4.0] for chaotic r."""
        min_val, max_val = 0.0, 4000.0
        new_min, new_max = 3.57, 4.0
        return new_min + ((value - min_val) / (max_val - min_val)) * (new_max - new_min)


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

    def mapping_Key(self, key_values):
        """Map float values in [0,1] to [0,255] bytes."""
        return [int(max(0.0, min(1.0, val)) * 255) for val in key_values]
