# IoT Sensor Node Battery Life: LTspice + Python

Comparing three power-supply designs for a battery-powered IoT sensor node that wakes up periodically to measure and transmit: an LDO, a standard buck converter, and a nano-power buck converter.

## Results
![Battery life analysis](battery_plot.png)

## Model
- Battery: 3.6 V lithium cell, 2400 mAh (80% usable)
- MCU rail: 1.8 V
- Load: 8 µA sleep, 3 mA measure for 50 ms, 20 mA transmit for 30 ms
- LDO: Iq = 1 µA. Buck: Iq = 25 µA, 90% efficient. Nano-power buck: Iq = 0.5 µA, 90% efficient
- In LTspice, the regulator and MCU are modeled as one behavioral current source driven by the load profile

## Summary
- **Problem:** Battery life depends on both how efficient the regulator is when the node is active and how little it draws while the node sleeps. A regulator that is good at one is often poor at the other.
- **Verification:** LTspice transient simulation of one 10 s cycle gives an average battery current of 84.03 µA (LDO) and 71.13 µA (buck), matching the Python model (84.0 µA and 71.1 µA).
- **Result:** The buck converter lasts longer only when the node wakes up more often than every 16.3 s. For slower duty cycles the LDO wins, because the buck's 25 µA quiescent current outweighs its efficiency. At a 60 s wake-up interval the LDO lasts 10.2 years versus 6.0 for the buck, and a nano-power buck reaches 18.4 years, about 1.8 times the LDO.
- **Takeaway:** For a node that sleeps most of the time, quiescent current matters more than conversion efficiency.

## Limitations
Battery self-discharge and temperature effects are not modeled, so the lifetimes are model estimates, not predictions for a real cell. Component values are typical, not taken from a specific part.

## Files
- `battery_ldo.asc`: LTspice model, LDO settings (k = 1, iq = 1u)
- `battery_buck.asc`: LTspice model, buck settings (k = 0.5556, iq = 25u)
- `battery_life.py`: battery life, efficiency and crossover analysis, and plots

## How to run
Install the libraries with `pip install numpy matplotlib`, then run `python battery_life.py`.
