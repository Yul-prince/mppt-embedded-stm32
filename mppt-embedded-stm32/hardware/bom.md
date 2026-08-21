# Bill of Materials

| Component | Part / Value | Notes |
|---|---|---|
| Microcontroller | STM32 Nucleo-F446RE | Runs the P&O algorithm, drives PWM, reads INA219 over I2C |
| Current/power sensor | INA219 breakout module | I2C high-side sensor, onboard 0.1Ω ("R100") shunt resistor |
| Solar panel | YAOWEI | Vmp = 18 V, Imp = 0.56 A, Voc = 21.2 V, Isc = 0.62 A |
| MOSFET | IRLZ44 | Boost converter switching element |
| Diode | 1N5822 | Boost converter freewheeling diode |
| Inductor | 220UH (2A) | Boost converter energy storage |
| Input capacitor | 47UF (25V) | Bulk capacitance at panel input, before INA219 |
| Output capacitor | 220UF (50V) | Boost converter output smoothing |
| Load | High Power Resistor 56R (15W) | What the converter output was connected to during testing |
| Breadboard | Prototyping platform |
| Jumper wires | Various | Logic connections (I2C, power) |
| Gate drive resistor | 100 ohm 10k ohm | Between PWM output and MOSFET gate, if applicable |

## Notes

- The INA219's screw terminals (VIN+/VIN−) carry the panel's actual current
  and are wired separately from the breakout's header pins, which are used
  only for the I2C/power logic connections (VCC, GND, SCL, SDA).
- The INA219 is placed between the panel and the input capacitor, so its
  voltage/current readings reflect the panel itself rather than
  converter-side transients.
