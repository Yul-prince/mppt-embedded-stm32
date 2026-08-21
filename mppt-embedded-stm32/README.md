# Embedded MPPT Solar Charge Controller (STM32)

Real-time Maximum Power Point Tracking (MPPT) for a solar panel, implemented
from scratch in C on an STM32 Nucleo-F446RE. A Perturb & Observe algorithm
adjusts the PWM duty cycle of a boost converter while an INA219 current/power
sensor feeds live voltage and current readings back over I2C.

This is the hardware follow-up to my earlier Python-only MPPT simulation:
mppt-python-simulation (https://github.com/Yul-prince/MPPT-PV-Boost).
That project validated the P&O control logic offline; this one implements the
same algorithm on real embedded hardware, closing the loop against an actual
solar panel and power stage.

## System overview

```
Solar Panel ──► INA219 (current/voltage sense) ──► Boost Converter ──► Load
                        │                                    ▲
                        │ I2C                                │ PWM (duty cycle)
                        ▼                                    │
                 STM32 Nucleo-F446RE ────────────────────────┘
                 (P&O algorithm, running in the main loop)
```

The STM32 reads panel voltage and current from the INA219 over I2C, computes
instantaneous power, and runs a Perturb & Observe loop that nudges the boost
converter's PWM duty cycle up or down each cycle to track the panel's Maximum
Power Point (MPP) as conditions change.

## Hardware used

| Component | Details |
|---|---|
| Microcontroller | STM32 Nucleo-F446RE |
| Current/power sensor | INA219 breakout (I2C, high-side, 0.1Ω / "R100" shunt) |
| Solar panel | Vmp = 18 V, Imp = 0.56 A, Voc = 21.2 V, Isc = 0.62 A |
| Converter topology | Boost converter, fixed-frequency PWM (TIM2) |
| MOSFET | [IRLZ44] |
| Diode | [1N5822] |
| Inductor | [220UH (2A)] |
| Output capacitor | [220UF (50V)] |

See [`hardware/bom.md`](hardware/bom.md) for the full parts list.

## Wiring

![Wiring photo](hardware/wiring_photo.jpeg)

- INA219 VIN+/VIN− sit in the panel's current path, before the input
  capacitor, so current and voltage readings reflect the panel itself rather
  than converter-side transients.
- INA219 VCC/GND/SCL/SDA connect to the Nucleo's 3.3V, GND, PB8, and PB9
  respectively.
- All grounds (panel, converter, INA219, STM32) share a single common
  ground.

## Algorithm: Perturb & Observe

Each control cycle:
1. Read panel voltage and current, compute `P = V × I`.
2. Compare this power reading to the previous cycle's.
3. If power increased, keep stepping duty cycle in the same direction.
   If power decreased, reverse direction.
4. Apply one small step to the duty cycle and repeat.

This is a hill-climbing strategy — the algorithm doesn't know the panel's
I-V curve in advance, but by always correcting toward "uphill" in power, it
converges on the MPP and hovers there with small oscillations as conditions
hold steady.

See [`firmware/main.c`](firmware/main.c) for the implementation.

## Results

### Full convergence test

Duty cycle starts low and steps upward, tracking power until it settles near
the panel's MPP.

![Convergence plot](results/full_test/convergence_plot.png)
![P-V trace](results/full_test/pv_curve_trace.png)
![Voltage and current](results/full_test/voltage_current_plot.png)

### Step size comparison

Two runs with different perturbation step sizes, showing the classic MPPT
trade-off: a larger step converges faster but oscillates more once near the
MPP; a smaller step is more stable at steady state but slower to get there.

![Convergence plot — step size comparison](results/step_size/convergence_plot.png)

### Disturbance / re-convergence test

Once settled at MPP, the panel's lighting was changed mid-run (marked on the
plot). The algorithm re-tracks to the new MPP without any manual
intervention, demonstrating adaptive tracking rather than convergence to a
single fixed point.

![Disturbance plot](results/disturbance/convergence_plot.png)

## Repository structure

```
firmware/    STM32 C source (CubeMX-generated project + main application code)
hardware/    Wiring photo and bill of materials
analysis/    Python scripts to log serial data and generate result plots
data/        Raw logged CSV data from each test run
results/     Generated PNG plots for each test run
```

## Reproducing this

1. Flash `firmware/main.c` via STM32CubeIDE to a Nucleo-F446RE wired as
   described above.
2. Install Python dependencies: `pip install pyserial matplotlib pandas`
3. Log a run: `python analysis/log_serial.py --port COM5 --duration 180 --out data/run1.csv`
4. Generate plots: `python analysis/plot_results.py --csv data/run1.csv --out results/ --pmp 10.1`

## Known limitations / future work

- Tested primarily under [outdoor sunlight / describe conditions] rather
  than controlled standard test conditions (STC), so absolute power numbers
  vary with real irradiance.
- No converter efficiency measurement yet — would need a second sensor on
  the output side to compare input vs. output power.
- P&O has known steady-state oscillation around the MPP; Incremental
  Conductance is a possible upgrade for tighter tracking under rapidly
  changing irradiance.
- No synchronous rectification — using a passive diode in the boost stage.

## License

This project is licensed under the MIT License — see [`LICENSE`](LICENSE).
