"""
Lorenz Attractor — continuous-time chaotic system for keystream generation.

This module implements the Lorenz system, a well-known set of nonlinear
differential equations originally developed to model atmospheric convection:

    dx/dt = s * (y - x)
    dy/dt = r * x - y - x * z
    dz/dt = x * y - b * z

The system exhibits deterministic chaos for suitable parameters, such as:
    s ≈ 10,  r ≈ 28,  b ≈ 8/3

In this module:
- Parameters (s, r, b), initial conditions (x0, y0, z0), and transient length
  are derived from the user key’s ASCII sum for key-dependent behavior.
- After discarding a warm-up period, the equations are integrated using
  Euler’s method to generate a sequence of (x, y, z) points.
- These points are mapped to byte values in [0, 255] to form a keystream.

The resulting keystream can be used for XOR-based symmetric encryption
and decryption of messages or multimedia data.
"""



from numpy import empty, array

class Lorenz_Attractor:
    def __init__(self, iteration=10000, iteration_time=0.01, s=10.0, r=28.0, b=2.667):
        """
        Args:
            iteration (int): number of integration steps to RECORD (post-transient)
            iteration_time (float): time step (Euler integration here)
            s (float), r (float), b (float): Lorenz parameters
        """
        self.iteration = iteration
        self.iteration_time = iteration_time
        self.s = s
        self.r = r
        self.b = b

        # key-dependent initial state (will be overwritten by set_params_from_key)
        self._x0, self._y0, self._z0 = 0.0, 1.0, 1.05
        self._transient = 0

    # --- key-dependent parameterization ---
    def set_params_from_key(self, sum_ascii: int):
        """
        Derive (s, r, b), initial (x0,y0,z0), and transient from key’s ASCII sum.

        Recommended bands:
          s ∈ [8, 12],  r ∈ [22, 38],  b ∈ [2.4, 3.0]
          (x0,y0,z0) ≈ (0.1..0.3, 0.8..1.2, 0.8..1.2)
          transient ∈ [100, 1000]
        """
        u = (sum_ascii % 1000) / 1000.0
        v = ((sum_ascii // 3) % 1000) / 1000.0
        w = ((sum_ascii // 7) % 1000) / 1000.0

        self.s = 8.0 + 4.0 * u             # [8, 12]
        self.r = 22.0 + 16.0 * v           # [22, 38]
        self.b = 2.4 + 0.6 * w             # [2.4, 3.0]

        self._x0 = 0.1 + 0.2 * u
        self._y0 = 0.8 + 0.4 * v
        self._z0 = 0.8 + 0.4 * w

        self._transient = 100 + int(900 * ((sum_ascii // 11) % 1000) / 1000.0)  # 100..1000

    def formule(self, xyz):
        """Return derivatives [dx, dy, dz] at current state."""
        x, y, z = xyz
        x_dot = self.s * (y - x)
        y_dot = self.r * x - y - x * z
        z_dot = x * y - self.b * z
        return array([x_dot, y_dot, z_dot])

    def execute(self):
        """
        Run transient warm-up (discard), then integrate `iteration` steps and
        return an array of shape (iteration+1, 3). First row is the state right
        AFTER the transient; kept for compatibility with existing mapping code.
        """
        dt = self.iteration_time

        # start at key-dependent initial state
        state = array([self._x0, self._y0, self._z0], dtype=float)

        # transient (discard)
        for _ in range(self._transient):
            state = state + self.formule(state) * dt

        # record post-transient trajectory (iteration+1 rows)
        xyzs = empty((self.iteration + 1, 3))
        xyzs[0] = state
        for i in range(self.iteration):
            state = state + self.formule(state) * dt
            xyzs[i + 1] = state
        return xyzs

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

    def mapping_key(self, xyzs):
        """
        Map Lorenz (x,y,z) to byte keys in [0,255], one per row.
        """
        key_values = []
        for i in range(xyzs.shape[0]):
            scaled = xyzs[i] * 100.0
            combined = int((scaled[0] + scaled[1] + scaled[2]) % 256)
            key_values.append(combined)
        return key_values
