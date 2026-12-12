import numpy as np
import matplotlib.pyplot as plt

# ---------- Battery ----------
V_BAT = 3.6                    # V (lithium thionyl-chloride cell)
CAP_MAH = 2400.0               # rated capacity (mAh)
USABLE = 0.80                  # usable fraction of capacity
CAP_UAH = CAP_MAH * 1000 * USABLE

# ---------- Load at the 1.8 V rail ----------
V_OUT = 1.8
I_SLEEP = 8e-6                 # sleep current (A)
I_MEAS, T_MEAS = 3e-3, 0.050   # measure phase: 3 mA for 50 ms
I_TX, T_TX = 20e-3, 0.030      # transmit phase: 20 mA for 30 ms
Q_ACTIVE = I_MEAS * T_MEAS + I_TX * T_TX   # extra charge per wake-up (coulombs)

# ---------- Regulator models: battery current = k * load current + Iq ----------
K_BUCK = V_OUT / (0.90 * V_BAT)            # 90% efficient converter
designs = {
    "LDO (Iq = 1 uA)": (1.0, 1e-6),
    "Buck (Iq = 25 uA)": (K_BUCK, 25e-6),
    "Nano-power buck (Iq = 0.5 uA)": (K_BUCK, 0.5e-6),
}


def load_avg(T):
    """Average load current (A) for one wake-up every T seconds."""
    return I_SLEEP + Q_ACTIVE / T


def bat_avg(T, k, iq):
    """Average battery current (A)."""
    return k * load_avg(T) + iq


def life_years(T, k, iq):
    """Battery life in years."""
    return CAP_UAH / (bat_avg(T, k, iq) * 1e6) / 8760.0


def efficiency(T, k, iq):
    """Average power efficiency: power at the load / power from the battery."""
    return (V_OUT * load_avg(T)) / (V_BAT * bat_avg(T, k, iq))


def crossover(d1, d2):
    """Wake-up interval (s) where two designs use the same battery current."""
    k1, q1 = d1
    k2, q2 = d2
    i_load = (q2 - q1) / (k1 - k2)
    return Q_ACTIVE / (i_load - I_SLEEP)


# ---------- Check against LTspice (wake-up every 10 s) ----------
print("=== Average battery current, wake-up every 10 s (compare with LTspice) ===")
for name, (k, iq) in designs.items():
    print(f"{name}: {bat_avg(10, k, iq) * 1e6:.1f} uA")

# ---------- Battery life ----------
print("\n=== Battery life ===")
for T in (10, 60, 300):
    print(f"\nWake-up every {T} s (average load {load_avg(T) * 1e6:.1f} uA):")
    for name, (k, iq) in designs.items():
        print(f"  {name}: battery {bat_avg(T, k, iq) * 1e6:.1f} uA | "
              f"life {life_years(T, k, iq):.1f} years | "
              f"efficiency {efficiency(T, k, iq) * 100:.0f} %")

names = list(designs)
T_x = crossover(designs[names[0]], designs[names[1]])
print(f"\nCrossover: below {T_x:.1f} s between wake-ups the buck lasts longer than the LDO; "
      f"above it the LDO wins.")

# ---------- Plots ----------
Ts = np.logspace(0, np.log10(600), 300)
fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(15, 4.5))

t = np.linspace(0, 0.4, 4000)
load = I_SLEEP + I_MEAS * ((t >= 0.10) & (t < 0.15)) + I_TX * ((t >= 0.20) & (t < 0.23))
ax1.semilogy(t, load * 1e6)
ax1.set_xlabel("Time (s)")
ax1.set_ylabel("Load current (uA)")
ax1.set_title("One wake-up cycle: sleep, measure, transmit")
ax1.grid(True, which="both", alpha=0.3)

for name, (k, iq) in designs.items():
    ax2.loglog(Ts, bat_avg(Ts, k, iq) * 1e6, label=name)
    ax3.semilogx(Ts, life_years(Ts, k, iq), label=name)

ax2.axvline(T_x, color="gray", ls=":")
ax2.set_xlabel("Time between wake-ups (s)")
ax2.set_ylabel("Average battery current (uA)")
ax2.set_title("Average battery current")
ax2.grid(True, which="both", alpha=0.3)
ax2.legend()

ax3.axvline(T_x, color="gray", ls=":")
ax3.set_xlabel("Time between wake-ups (s)")
ax3.set_ylabel("Battery life (years)")
ax3.set_title(f"Battery life (crossover at {T_x:.1f} s)")
ax3.grid(True, which="both", alpha=0.3)
ax3.legend()

plt.tight_layout()
plt.savefig("battery_plot.png", dpi=200)
plt.show()