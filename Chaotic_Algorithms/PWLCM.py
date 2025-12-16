"""
Piecewise Linear Chaotic Map (PWLCM) — one-dimensional chaotic map for keystream generation.

This module implements the PWLCM, a simple but effective chaotic map commonly used in
encryption and random number generation. The map is defined piecewise as:

    f(x) = x / p              for 0 ≤ x < p
           (1 - x) / (1 - p)  for p ≤ x < 1

The system generates values in (0, 1) that exhibit strong chaotic behavior when the
breakpoint p is in the range [0.2, 0.5].

In this implementation:
- The control parameter `p`, initial condition `x0`, and transient length are
  derived from the user's ASCII key sum.
- A warm-up phase discards initial iterations to eliminate key bias.
- The map is then iterated `n` times to generate a sequence of real values in (0,1).
- These values are scaled to [0, 255] to produce a keystream suitable for
  XOR-based symmetric encryption or decryption.

PWLCM is favored for its simplicity, strong mixing behavior, and lightweight computation,
making it ideal for real-time secure multimedia applications.
"""



class PWLCM:
    def __init__(self, p=0.3, x0=0.4, n=100, transient=0):
        """
        Args:
            p (float): control parameter in (0,1); a good chaotic band is ~[0.2, 0.5]
            x0 (float): initial value in (0,1)
            n (int): number of output samples after the transient
            transient (int): warm‑up iterations (discarded)
        """
        self.p = p
        self.x0 = x0
        self.n = n
        self.transient = transient

    # --- key-dependent parameterization ---
    def set_params_from_key(self, sum_ascii: int):
        """
        Derive p, x0, and transient from the key's ASCII sum.

        p ∈ [0.2, 0.5], x0 ∈ (0.001, 0.999), transient ∈ [100, 1000]
        """
        u = (sum_ascii % 1000) / 1000.0
        v = ((sum_ascii // 3) % 1000) / 1000.0
        w = ((sum_ascii // 7) % 1000) / 1000.0

        self.p = 0.2 + 0.3 * u            # [0.2, 0.5] — robust chaotic region
        self.x0 = 0.001 + 0.998 * v       # (0.001, 0.999)

        # Keep x0 away from the breakpoint p
        if abs(self.x0 - self.p) < 1e-3:
            self.x0 = (self.x0 + 0.01) % 0.999
            if self.x0 == 0.0:
                self.x0 = 0.001

        self.transient = 100 + int(900 * w)  # 100..1000

    def pwlcm_formule(self, x, p):
        """
        Piecewise definition:
            0 <= x < p   → f(x) = x / p
            p <= x < 1   → f(x) = (1 - x) / (1 - p)
        """
        # clamp to (0,1) for numerical safety
        if x <= 0.0:
            x = 1e-12
        elif x >= 1.0:
            x = 1.0 - 1e-12

        if 0.0 <= x < p:
            return x / p
        elif p <= x < 1.0:
            return (1.0 - x) / (1.0 - p)
        else:
            # should not occur; keep within unit interval
            return (x % 1.0)

    def generate_sequence(self):
        """
        Run transient warm‑up, then return n samples in (0,1).
        Use `normalize_sequence` to map to byte range [0,255].
        """
        seq = []
        x = self.x0

        # transient (discard)
        for _ in range(self.transient):
            x = self.pwlcm_formule(x, self.p)

        # production
        for _ in range(self.n):
            x = self.pwlcm_formule(x, self.p)
            seq.append(x)
        return seq

    def normalize_sequence(self, sequence):
        """Map [0,1) → [0,255] as integers."""
        return [int(max(0.0, min(0.999999, val)) * 255) for val in sequence]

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
