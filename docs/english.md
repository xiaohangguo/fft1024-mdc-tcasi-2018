# FFT1024 | Dual-lane radix-2² MDC

This project implements a 1024-point complex forward FFT in SystemVerilog. Five pairs of butterfly stages process two samples per cycle. Each frame occupies 512 cycles. The baseline has 529 cycles of first-output latency. The pipelined implementation has 577.

![Datapath](../figures/architecture.svg)

## Run the regression

From the repository root on Linux with Python 3, Bash, Make and Icarus Verilog installed, run `make test`. A standard-library-only audit is available with `make check`. The tests regenerate the ROMs and top levels and compare them against the checked-in files. They compare 22 consecutive frames of complex samples and verify the output-valid window cycle by cycle. Build outputs go under `build/`.

Use [core.sv](../rtl/core.sv) with either [uni.sv](../rtl/uni.sv) or [var.sv](../rtl/var.sv). For the optimized design, use [ahead.sv](../rtl/ahead.sv) with [var.sv](../rtl/var.sv). Select exactly one pair. Load the ROMs from the repository root.

## Data contract

The synchronous active-low reset clears control state. On input cycle t of a frame, drive x[t] and x[t+512] as real 0, imaginary 0, real 1, imaginary 1, most significant field first. Each signed component uses 16 bits with 15 fractional bits. Keep input valid high for complete frames. The output contains four sign-extended 36-bit fields in the same order. At output pair t the bin numbers are the ten-bit reversals of 2t and 2t+1. Use 21 fractional bits for var and ahead, 4 for uni. External stream reordering is excluded.

## What was verified

- The bit-true model and three RTL variants agree on all 22,528 complex samples per variant.
- The archived 55 nm routed design passed a 22-frame gate-delay simulation at 1.538 ns nominal and 1.600 ns with both wire R and C increased by 15%. Setup fails at 660 MHz nominal and 650 MHz under stress.
- The nominal sustained rate of 1300.39 MSample/s is calculated from the clock and two valid samples per cycle. At 600 MHz the estimated steady energy is 301.625 nJ per FFT.
- The [paper](https://doi.org/10.1109/TCSI.2018.2831007) reports a 65 nm chip. The 0.4 V and 0.6 V points remain unverified. Delay simulation uses typical cells and custom distributed RC. A separate [600 MHz STA sweep](../figures/corners.svg) passes five of eight cell corners at nominal wire RC. All three slow corners fail setup. At 225 MHz the cold slow corner meets setup and hold but retains 697 slew and 70 capacitance violations. [All 12 operating points](../results/corners.json) include the reduced-frequency tests. Some enclosure rules were skipped by the router. [Full-core digital LVS matched](../results/digital-lvs.json) on the original GDS and CDL. All 1,632 ambiguous net pairings were independently traced to constant outputs with no receivers. This MOS3 deck does not establish bulk, well or power continuity. All [12 selected enclosure checks](../results/enclosure.json) completed without markers. Full-deck DRC remains open.

See the [design report](../report.md), [timing sweep](../results/timing.json) and [reproduction guide](reproduction.md). Original code is MIT licensed. Third-party libraries and physical databases are excluded.

[Layout verification](verification.md) covers independent DEF/GDS placement and Verilog/CDL pin checks, plus the open digital LVS and DRC procedure. The [critical path diagram](../figures/critical.svg) joins placement origins in timing order. It is not a routed wire trace.

The [routing detail](../figures/routing.svg) shows real top-level metal for all nets within 12 µm on each side of the AOI221 placement origin. It excludes via instances and library cell internals.

A separate 37-rule density and boundary run completed with zero execution errors and 43 markers. The full 714-rule run remains in progress. [Summary and categories](../results/density-drc.json) · [marker database](../results/density-drc.lyrdb).
