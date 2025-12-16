"""
Tent Map — piecewise linear chaotic map for keystream generation.

This module implements the Tent map, a simple one-dimensional chaotic system
defined as:

    x_{k+1} = r * x_k             if x_k < 0.5  
              r * (1 - x_k)       if x_k ≥ 0.5

The system exhibits chaotic behavior for r ∈ [1.6, 2.0], and is known for its
computational simplicity and strong mixing properties, making it suitable for
pseudo-random number generation and cryptographic applications.

In this implementation:
- The slope parameter `r`, initial condition `x0`, and transient length are
  deterministically derived from the user's key (ASCII sum).
- A warm-up phase discards initial iterations to remove initial bias.
- The final keystream is produced by iterating the map `n` times and scaling
  the output to the byte range [0, 255].

The resulting keystream can be used for XOR-based symmetric encryption and decryption.
"""



class Tent_Map:
    def __init__(self, x0=0.5, r=1.8, n=100, transient=0):
        """
        Initializes the Tent Map with specified parameters.

        Args:
            x0 (float): initial value (0,1)
            r  (float): slope parameter ~ chaos control
            n  (int)  : number of values to output (after transient)
            transient (int): number of warmup iterations to discard
        """
        self.x0 = x0
        self.r = r
        self.n = n
        self.transient = transient

    def formula(self, x, r):
        """One iteration of Tent Map."""
        return r * x if x < 0.5 else r * (1 - x)

    # --- NEW: key-dependent parameterization ---
    def set_params_from_key(self, sum_ascii: int):
        """
        Derive r, x0, transient from the key's ASCII sum (deterministic).

        r ∈ [1.6, 2.0], x0 ∈ (0.05, 0.95), transient ∈ [100, 1000]
        """
        u = (sum_ascii % 1000) / 1000.0
        v = ((sum_ascii // 3) % 1000) / 1000.0
        w = ((sum_ascii // 7) % 1000) / 1000.0

        self.r = 1.6 + (0.4 * u)         # [1.6, 2.0]                     
        self.x0 = 0.05 + 0.9 * v         # (0.05, 0.95)
        self.transient = 100 + int(900 * w)  # 100..1000

    def execute(self):
        """
        Run transient steps (discard), then produce n values.
        Returns:
            list[float]: sequence in approx [0,1]
        """
        x = self.x0

        # warmup: do not record
        for _ in range(self.transient):
            x = self.formula(x, self.r)

        values = [x]
        for _ in range(self.n - 1):
            x = self.formula(x, self.r)
            values.append(x)
        return values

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

    def mapping_key(self, values):
        """
        Map float values (≈[0,1]) to byte range [0,255].
        (Linear scaling; API name preserved.)
        """
        out = []
        for v in values:
            if v < 0.0: v = 0.0
            if v > 1.0: v = 1.0
            out.append(int(v * 255))
        return out
