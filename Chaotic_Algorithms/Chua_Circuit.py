"""
Chua's Circuit — chaotic system for keystream generation.

This module implements the Chua circuit, a nonlinear electronic circuit known for 
its rich chaotic dynamics. The system is modeled by a set of three coupled 
nonlinear differential equations involving the variables (x, y, z):

    dx/dt = α * (y - x - f(x))
    dy/dt = x - y + z
    dz/dt = -β * y

where:
    f(x) = m1 * x + 0.5 * (m0 - m1) * (|x + 1| - |x - 1|)

Parameters:
- α, β   : Control parameters affecting chaotic behavior
- m0, m1 : Piecewise-linear slopes of the nonlinear resistor
- x0, y0, z0 : Initial state
- transient : Number of initial iterations discarded

All parameters are derived from a key-based ASCII sum to ensure deterministic,
key-dependent behavior. After discarding the transient samples, the system is
numerically integrated, and the (x, y, z) outputs are combined and mapped to 
a keystream in [0, 255] for use in XOR-based symmetric encryption.
"""



from numpy import linspace
from scipy.integrate import solve_ivp

class Chua_Circuit:
    def __init__(self, alpha=15.6, beta=28.0, m0=-1.143, m1=-0.714):
        self.alpha = alpha
        self.beta = beta
        self.m0 = m0
        self.m1 = m1

        # key-dependent initial state / transient
        self.initial_state = [0.1, 0.0, 0.0]
        self._transient = 0

    # --- key-dependent parameterization (preferred) ---
    def set_params_from_key(self, sum_ascii: int):
        """
        Derive α, β, (m0,m1) lightly, initial state, and transient from key.

        α ∈ [12,16], β ∈ [24,32], m0 ∈ [-1.20,-1.05], m1 ∈ [-0.80,-0.60]
        initial_state around small values; transient ∈ [100, 1000]
        """
        u = (sum_ascii % 1000) / 1000.0
        v = ((sum_ascii // 3) % 1000) / 1000.0
        w = ((sum_ascii // 7) % 1000) / 1000.0

        self.alpha = 12.0 + 4.0 * u       # [12, 16]
        self.beta  = 24.0 + 8.0 * v       # [24, 32]

        # small variation in diode slopes (stays within typical chaotic ranges)
        self.m0 = -1.20 + 0.15 * u        # [-1.20, -1.05]
        self.m1 = -0.80 + 0.20 * v        # [-0.80, -0.60]

        self.initial_state = [0.05 + 0.1 * u, 0.02 + 0.1 * v, 0.02 + 0.1 * w]
        self._transient = 100 + int(900 * ((sum_ascii // 11) % 1000) / 1000.0)  # 100..1000

    def chua_ode(self, t, state):
        x, y, z = state
        fx = self.m1 * x + 0.5 * (self.m0 - self.m1) * (abs(x + 1.0) - abs(x - 1.0))
        dx = self.alpha * (y - x - fx)
        dy = x - y + z
        dz = -self.beta * y
        return [dx, dy, dz]

    def generate_keys_chua_xyz(self, length):
        """
        Integrate with a transient; discard it; then return `length` byte keys.

        Returns:
            list[int]: length‑`length` list of values in [0,255]
        """
        # choose a step that yields (transient + length) samples
        total = self._transient + length
        # time horizon proportional to total samples
        t_span = (0.0, total * 0.02)
        t_eval = linspace(t_span[0], t_span[1], total)

        sol = solve_ivp(self.chua_ode, t_span, self.initial_state, t_eval=t_eval, method='RK45')

        x_vals = sol.y[0]
        y_vals = sol.y[1]
        z_vals = sol.y[2]

        keys = []
        # discard transient part
        for x, y, z in zip(x_vals[self._transient:], y_vals[self._transient:], z_vals[self._transient:]):
            combined = (abs(x % 1.0) * 13.0 + abs(y % 1.0) * 29.0 + abs(z % 1.0) * 7.0) % 1.0
            key = int(combined * 255.0)
            keys.append(key)
        return keys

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
