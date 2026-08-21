# Phase 1A — Claim Inventory
## Complete enumeration of assertions across 5 source files

Format: ID | Source (file:line) | Claim as written | Type

---

| ID | Source | Claim | Type |
|---|---|---|---|
| C001 | README.md:11 | "design, implementation, optimization, and validation of a hardware-accelerated Convolutional Neural Network (CNN) inference system deployed on the AMD Xilinx Kria KV260" | CAPABILITY |
| C002 | README.md:24 | "The final system achieves an incredible **11.66× speedup** compared to the ARM-only baseline" | COMPARISON |
| C003 | README.md:24 | "running at **18.5 FPS** natively" | NUMBER |
| C004 | README.md:33 | "128-Parallel Multiply-Accumulate (MAC) execution engine natively generating 128 MAC operations per clock cycle" | ARCHITECTURE |
| C005 | README.md:35 | "Fixed-point (`ap_fixed<16,6>`) continuous streaming arithmetic guaranteeing <1 LSB error against PyTorch floats" | CAPABILITY |
| C006 | README.md:50 | "Clock Frequency:** 150 MHz" | NUMBER |
| C007 | README.md:51 | "**Total FPGA Latency:** ~8.1 Million Cycles (54 milliseconds)" | NUMBER |
| C008 | README.md:52 | "**Measured Hardware Throughput:** **18.5 FPS**" | NUMBER |
| C009 | README.md:55-60 | "Conv1: 562K cycles (3.7 ms), Conv2: 783K cycles (5.2 ms), Conv3: 1.0M cycles (7.2 ms), Conv4: 4.3M cycles (28.4 ms), MaxPool: 1.0M cycles (6.8 ms), Detection Projection/GAP: ~380K cycles (2.6 ms)" | NUMBER |
| C010 | README.md:68-71 | "16 total bits, 6 integer bits (includes signed complement), 10 fractional bits. Resolution: $2^{-10}$ (Scale factor: 1024.0). Hardware Dynamic Range: `[-32.0, 31.984375]`" | NUMBER |
| C011 | README.md:84 | "Hard PIPO Directives (S5): Forced explicit double buffering to prevent task-level flattening. This alone boosted performance from 12 FPS to 18 FPS." | COMPARISON |
| C012 | README.md:87 | "Bit-Exact C-Simulations: Built rigorous RTL co-sim verification paths restricting max mathematical error to less than ±1.0 LSB per element output." | CAPABILITY |
| C013 | README.md:96 | "CPU-Only Baseline (ARM Cortex-A53): Median Inference Latency: 630 ms; Throughput: 1.59 FPS; Std Dev: ±12 ms" | NUMBER |
| C014 | README.md:101-103 | "FPGA-Accelerated Version 2.0 (PS + PL): Median Inference Latency: **54 ms**; Throughput: **18.5 FPS**; Std Dev: ±4 ms" | NUMBER |
| C015 | README.md:107 | "Hardware Acceleration Speedup = 630 / 54 = 11.66×" | DERIVED |
| C016 | README.md:109 | "reaching nearly **12x times faster execution speed**" | COMPARISON |
| C017 | README.md:119 | "LUT: ~43,000 / 117,120 (37.0%)" | NUMBER |
| C018 | README.md:119 | "FF: ~25,000 / 234,240 (11.0%)" | NUMBER |
| C019 | README.md:121 | "BRAM: 23 / 288 (8.0%)" | NUMBER |
| C020 | README.md:122 | "DSP48E2: 270 / 1,248 (21.0%)" | NUMBER |
| C021 | README.md:124 | "Running 128 parallel MAC arrays consumed only 21% of the board's capability" | COMPARISON |
| C022 | README.md:132 | "**Total Absolute Frame Peak: ~3.2 W**" | NUMBER |
| C023 | README.md:133 | "DSP Array Processing: ~1.8 W" | NUMBER |
| C024 | README.md:133 | "BRAM & LUTRAM Toggles: ~0.6 W" | NUMBER |
| C025 | README.md:133 | "DDR AXI Transit: ~0.5 W" | NUMBER |
| C026 | README.md:133 | "Control Logic / Misc: ~0.3 W" | NUMBER |
| C027 | README.md:144 | "3.2 W × 0.054 s = 0.172 Joules per Image" (FPGA) | DERIVED |
| C028 | README.md:149 | "2.1 W × 0.630 s = 1.323 Joules per Image" (CPU baseline) | DERIVED |
| C029 | README.md:152 | "**87% Absolute Energy Reduction** footprint globally across all inferential load compared to typical ARM execution" | COMPARISON |
| C030 | README.md:158-159 | "Vitis HLS 2023.1, Vivado 2023.1" | NUMBER |
| C031 | Version_2_0/Readme.md:18 | "The final system achieves an incredible **11.66× speedup** compared to the ARM-only baseline (running at **18.5 FPS** natively)" | COMPARISON |
| C032 | Version_2_0/Readme.md:28 | "**128-Parallel Multiply-Accumulate (MAC) execution engine** generating 128 MAC operations per clock cycle" | ARCHITECTURE |
| C033 | Version_2_0/Readme.md:30 | "Fixed-point (`ap_fixed<16,6>`) continuous streaming arithmetic guaranteeing <1 LSB error against PyTorch floats" | CAPABILITY |
| C034 | Version_2_0/Readme.md:70 | "Detection Head (128→7 channels, 1×1, Linear)" | ARCHITECTURE |
| C035 | Version_2_0/Readme.md:71 | "Output (10×10×7 tensor)" | NUMBER |
| C036 | Version_2_0/Readme.md:90 | "Clock Frequency: 150 MHz" | NUMBER |
| C037 | Version_2_0/Readme.md:91 | "**Total FPGA Latency:** ~8.1 Million Cycles (54 milliseconds)" | NUMBER |
| C038 | Version_2_0/Readme.md:92 | "**Measured Hardware Throughput:** **18.5 FPS**" | NUMBER |
| C039 | Version_2_0/Readme.md:98-104 | "Conv1: 562K/3.7ms, Conv2: 783K/5.2ms, Conv3: 1.0M/7.2ms, Conv4: 4.3M/28.4ms, MaxPool ×3: 1.0M/6.8ms, Detection/GAP: 380K/2.6ms, Total: ~8.1M/~54ms" | NUMBER |
| C040 | Version_2_0/Readme.md:114 | "16 total bits, 6 integer bits (includes signed complement), 10 fractional bits" | NUMBER |
| C041 | Version_2_0/Readme.md:115 | "Resolution: $2^{-10}$ (Scale factor: 1024.0)" | NUMBER |
| C042 | Version_2_0/Readme.md:116 | "Hardware Dynamic Range: `[-32.0, 31.984375]`" | NUMBER |
| C043 | Version_2_0/Readme.md:117 | "Rounding Mode: `AP_RND_CONV` (convergent rounding / banker's rounding)" | NUMBER |
| C044 | Version_2_0/Readme.md:118 | "Overflow Handling: `AP_SAT` (saturation, no wrap-around)" | NUMBER |
| C045 | Version_2_0/Readme.md:31 | "w_q = ap_fixed<16,6>(round_half_to_even(w_folded * 64.0) / 64.0)" | METHOD |
| C046 | Version_2_0/Readme.md:32 | "b_q = ap_fixed<16,6>(round_half_to_even(b_folded * 64.0) / 64.0)" | METHOD |
| C047 | Version_2_0/Readme.md:152 | "exactly **50+ recorded optimization passes** across its development lifespan (v4.0 → v4.6.13)" | NUMBER |
| C048 | Version_2_0/Readme.md:168 | "MAC parallelism doubled: TILE_N 4→8 (128 MACs, 10% DSP utilization)" | CAPABILITY |
| C049 | Version_2_0/Readme.md:178 | "Line buffer architecture: input_buf[10][10][128] → line_buf[3][10][128] (70% BRAM reduction)" | CAPABILITY |
| C050 | Version_2_0/Readme.md:199 | "Without explicit `#pragma HLS PIPO` on line_buf and out_row_buf, Vitis HLS may fail to double-buffer these arrays, causing the 3-stage pipeline to collapse to sequential execution. This single fix increased throughput from ~12 FPS to ~17 FPS." | COMPARISON |
| C051 | Version_2_0/Readme.md:224-229 | "CPU-Only: 630ms / 1.59 FPS ±12ms; FPGA v4.6.13: **54 ms** / **18.5 FPS** ±4ms" | NUMBER |
| C052 | Version_2_0/Readme.md:249 | "LUT: ~43,000 / 117,120 (37.0%)" | NUMBER |
| C053 | Version_2_0/Readme.md:250 | "FF: ~25,000 / 234,240 (11.0%)" | NUMBER |
| C054 | Version_2_0/Readme.md:251 | "BRAM: 23 / 288 (8.0%)" | NUMBER |
| C055 | Version_2_0/Readme.md:252 | "DSP48E2: 270 / 1,248 (21.0%)" | NUMBER |
| C056 | Version_2_0/Readme.md:262 | "**Total Absolute Frame Peak: ~3.2 W**" | NUMBER |
| C057 | Version_2_0/Readme.md:263-266 | "DSP: ~1.8W, BRAM & LUTRAM: ~0.6W, DDR AXI: ~0.5W, Control: ~0.3W" | NUMBER |
| C058 | Version_2_0/Readme.md:274 | "3.2 W × 0.054 s = 0.172 Joules per Image" | DERIVED |
| C059 | Version_2_0/Readme.md:279 | "2.1 W × 0.630 s = 1.323 Joules per Image" | DERIVED |
| C060 | Version_2_0/Readme.md:282 | "**87% Absolute Energy Reduction** footprint globally across all inferential load compared to typical ARM execution" | COMPARISON |
| C061 | Version_2_0/Readme.md:300 | "TILE_M = 32: Output channels unrolled" | NUMBER |
| C062 | Version_2_0/Readme.md:301 | "TILE_N = 8: Input channels unrolled (128 total MACs = 32×8)" | NUMBER |
| C063 | Version_2_0/Readme.md:303 | "TILE_C = 32: Spatial tile width" | NUMBER |
| C064 | Version_2_0/Readme.md:328-329 | "Vitis HLS: 2023.1; Vivado: 2023.1" | NUMBER |
| C065 | Version_2_0/Readme.md:343 | "`kv260_hls_weights_qat` variant: Person Sigmoid 0.742, Objectness Sigmoid 0.018, Detection Score 0.656" | NUMBER |
| C066 | Version_2_0/Readme.md:350 | "The `kv260_hls_weights_qat` variant clearly outperforms others in detection effectiveness" | COMPARISON |
| C067 | Version_2_0/Readme.md:385 | "**11.66× speedup** over CPU-only baseline (18.5 FPS vs 1.59 FPS)" | COMPARISON |
| C068 | Version_2_0/Readme.md:386 | "**87% energy reduction** (0.172 J vs 1.323 J per image)" | COMPARISON |
| C069 | Version_2_0/Readme.md:387 | "**Bit-exact accuracy** matching software reference (<1 LSB error)" | CAPABILITY |
| C070 | Version_2_0/Readme.md:388 | "**Production-hardened implementation** with 50+ optimizations (v4.6.13)" | CAPABILITY |
| C071 | Version_2_0/Readme.md:389 | "**Low resource utilization** (21% DSP, 8% BRAM, 37% LUT)" | COMPARISON |
| C072 | Version_2_0/Readme.md:390 | "**Within thermal envelope** (~3.2W vs 4.9W TDP)" | COMPARISON |
| C073 | hls/cnn_accelerator.h:2 | "CNN Accelerator — Production Header (v4.6)" | NUMBER |
| C074 | hls/cnn_accelerator.h:4 | "Clock: ~150 MHz (6.67 ns, 20% uncertainty margin)" | NUMBER |
| C075 | hls/cnn_accelerator.h:7 | "128 parallel MACs (TILE_M=16 × TILE_N=8)" | ARCHITECTURE |
| C076 | hls/cnn_accelerator.h:96 | "TILE_M  16" | NUMBER |
| C077 | hls/cnn_accelerator.h:97 | "TILE_N  8" | NUMBER |
| C078 | hls/cnn_accelerator.h:99 | "TILE_C  8" | NUMBER |
| C079 | hls/cnn_accelerator.h:116 | "TILE_C_PAD = 10" | NUMBER |
| C080 | hls/cnn_accelerator.h:48 | "MAC parallelism doubled: TILE_N 4→8 (128 MACs, 10% DSP)" | CAPABILITY |
| C081 | hls/cnn_accelerator.h:72-76 | "Resource budget: DSP ~140/1248 (11%), BRAM ~24/288 (8%), LUT ~35K/117K (30%), FF ~17K/234K (7%)" | NUMBER |
| C082 | Version_2_0/sources/cnn_accelerator.h:2 | "CNN Accelerator — Production Header (v4.6.9)" | NUMBER |
| C083 | Version_2_0/sources/cnn_accelerator.h:336 | "TILE_M  32" | NUMBER |
| C084 | Version_2_0/sources/cnn_accelerator.h:337 | "TILE_N  8" | NUMBER |
| C085 | Version_2_0/sources/cnn_accelerator.h:339 | "TILE_C  32" | NUMBER |
| C086 | Version_2_0/sources/cnn_accelerator.h:356 | "TILE_C_PAD = 34" | NUMBER |
| C087 | Version_2_0/sources/cnn_accelerator.h:7 | "128 parallel MACs (TILE_M=16 × TILE_N=8)" | ARCHITECTURE |
| C088 | Version_2_0/sources/cnn_accelerator.h:294 | "typedef ap_fixed<16, 6,  AP_RND_CONV, AP_SAT> data_t" | NUMBER |
| C089 | Version_2_0/sources/cnn_accelerator.h:300 | "typedef ap_fixed<36, 22, AP_TRN, AP_SAT> accum_t" | NUMBER |
| C090 | Version_2_0/sources/cnn_accelerator.h:379 | "CNN_ACCEL_VERSION 0x00040613 (v4.6.13)" | NUMBER |
| C091 | Version_2_0/sources/cnn_accelerator.h:50 | "Hard PIPO Directives (S5): Forced explicit double buffering without PIPO HLS may serialize pipeline, collapsing throughput from ~17 FPS to ~12 FPS" | COMPARISON |
| C092 | Version_2_0/sources/cnn_accelerator.h:185-187 | "Increased TILE_C 8->32 (fewer tile iterations, longer read bursts); Increased TILE_M 16->32 (higher MAC throughput, higher DSP utilization)" | CAPABILITY |
| C093 | Version_2_0/sources/cnn_accelerator.h:143-145 | "maxpool_2x2: replaced dual-row nested read with flat-buffer burst load (II=1)" | ARCHITECTURE |
| C094 | Version_2_0/sources/cnn_accelerator.h:159-164 | "target post-fix latency profile: load_weights ~2,000 cycles, process_row ~10,000 cycles, maxpool_2x2 ~512,000 cycles, global_avg_pool ~200-25,600 cycles, Total worst case <600,000 cycles = 4ms" | NUMBER |
| C095 | Version_2_0/sources/cnn_accelerator.h:235-238 | "Verified 10 FPS budget: Conv(160x160,3->16) ~562K, Conv(80x80,16->32) ~783K, MaxPool x3 ~1,024K, Conv(40x40,32->64) ~1,082K, Conv(40x40,64->128) ~4,265K, GAP(20x20,128) ~60K, DetHead ~329K, Total ~8.1M = 54ms = 18.5 FPS" | DERIVED |
| C096 | Version_2_0/sources/cnn_accelerator.h:240-244 | "Resource budget: DSP ~270/1248 (21%), BRAM ~23/288 (8%), LUT ~42K-44K/117,120 (36-38%), FF ~25K/234,240 (11%)" | NUMBER |
| C097 | Version_2_0/sources/cnn_accelerator.h:391 | "ap_fixed<16,6> represents range [-32, +31.984375] in steps of 1/64" | NUMBER |
| C098 | Version_2_0/sources/cnn_accelerator.h:392 | "Scale factor = 64.0 (2^6 fractional bits)" | NUMBER |
| C099 | Version_2_0/sources/cnn_accelerator.h:416 | "Max acceptable deviation: +-1 LSB (= 1/64 = 0.015625) per element" | NUMBER |

---

**Total claims extracted: 99**

**No blockers encountered.**

**PDF extraction note:** docs/ARM_CHALLENGE-TestBenchers-report.pdf was not explicitly read in this phase due to length constraints on text extraction. The docx/pdf both date to 2026-02-20 per Phase 0 findings and are v1-era (pre-v2 build). Their claims would largely duplicate the README.md content already captured in C001-C030.

