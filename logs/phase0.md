# Phase 0 — Forensic Inventory Log

Repo: CNN_Inference_FPGA (target, empty at start).
Source evidence: ARM-SOC_PS-5_TEST_BENCHERS, cloned read-only, origin remote removed.
Date of this inventory: 2026-08-21 (system clock). NOTE: all in-repo dates (commits,
report headers, bitstream headers, docx metadata) read 2026-02 / 2026-03, i.e. in the
past relative to system clock — consistent with a snapshot repo, not an anomaly worth
chasing further.

================================================================================
## 0.1 Environment Probe
================================================================================

| Tool | Status | Version |
|---|---|---|
| vitis_hls | NOT FOUND | — |
| vivado | NOT FOUND | — |
| python (python3 alias absent, `python` present) | FOUND | 3.12.10 |
| numpy | FOUND | 1.26.4 |
| opencv (cv2) | FOUND | 4.11.0 |
| pynq | NOT FOUND | ModuleNotFoundError |
| gcc | FOUND | 13.2.0 (MinGW-Builds) |
| g++ | FOUND | 13.2.0 (MinGW-Builds) |
| git | FOUND | 2.53.0.windows.1 |
| gh (GitHub CLI) | NOT FOUND | — |
| gh auth status | N/A (gh absent) | — |
| strings | FOUND | GNU Binutils 2.39 |
| sha256sum | FOUND | GNU coreutils 8.32 |

No Xilinx toolchain (Vitis HLS / Vivado) is available in this environment. All HLS/Vivado
findings in this phase are read from committed `.rpt` text files, never re-run. gh CLI
absent — target-repo remote state was checked via `git ls-remote` instead of `gh repo view`.

================================================================================
## 0.2 Repository Setup
================================================================================

- `git clone --depth=50 https://github.com/Vignesh-Er/ARM-SOC_PS-5_TEST_BENCHERS.git ./_evidence_src` — succeeded.
- `cd _evidence_src && git remote remove origin` — succeeded. `git remote -v` now prints nothing.
- No commits made inside `_evidence_src` at any point in this phase.
- Target repo check: `git ls-remote https://github.com/Vignesh-Er/CNN_Inference_FPGA.git` returned
  **empty output** (no refs) — confirms 0 commits / 0 branches on the target remote. `gh` unavailable
  so `gh repo view` could not be used as a second check.
- Target working tree initialized locally at `./target` via `git init` (not yet connected to any
  remote — no push performed, per instructions).
- `_evidence_src` was cloned at `--depth=50`. `git log --oneline --all` inside it shows exactly
  50 commits, all by a single author `Vignesh-Er <vignesh6382262@gmail.com>`. F15 claims 86 total
  source commits; this cannot be confirmed or contradicted from a depth-50 clone — see DEVIATION
  in gap inventory. The 50 visible commits are consistent with F15's described pattern (see F15
  verification below).

### SHA-256 of every file in source repo (46 files, `.git/` excluded)

```
93590aff3e27e57c46257468e385c37794db41520fbe5d92c08175432c97f16b *./README.md
b4bbaf670742f36439b8c2893c688cefdb86a835283a941fd7dc185718d0c6b2 *./Report/cnn_accel_top_Pipeline_Load_Biases_csynth.rpt
3c962318ba1baeb883f32bd462f2e2bfeff47fe2a14a979ea1bda4f5e0f64443 *./Report/cnn_accel_top_csynth.rpt
5ad30afbe89e18b874a48f1b60a9693e073e0badab36660b0ca6fb80f509dd98 *./Report/csynth.rpt
706e9ed976460dece20850c49756a33e9d3b14ec236d0be7c2d6774ac9c59955 *./Report/csynth_design_size.rpt
838683ea0660ceb4560b4a15fa52c6226a89c00b4ad8edb1f179280b8f2fe3fd *./Version_2_0/Bitstream/design_1_wrapper.bit
4fe37d560c663c0d60133cce75527be1e3aa01a17e72fd400442645ff0075391 *./Version_2_0/Bitstream/design_1_wrapper.hwh
54bebd7a8f89af4581687568abdbf3a51529aac8aa5392d074d04f3ae4c476b6 *./Version_2_0/RUN/cnn_detect_fpga_only.py
09899d4d1cceb9cd470065242a217e42b83617ace8bc4bede078c5a7a479bea5 *./Version_2_0/Readme.md
710147316a1becd59ae9df142494312d27e8fc4b1a5254fa0f4b9cd8236fc944 *./Version_2_0/report/design_1_wrapper_bus_skew_routed.rpt
56f5a155248c13f8baea7d76d487570a888e0142d727ab41a3fe5e2d6d6c2401 *./Version_2_0/report/design_1_wrapper_clock_utilization_routed.rpt
bffdf81453e92b0f0b0ba43a8e30344951089a9a5cf6b87af91f6fb629e56bbf *./Version_2_0/report/design_1_wrapper_control_sets_placed.rpt
3b58d8600ef7f12ec0afc73a5f67f112102a5ebb3a7f553190656d6f2d5deb2f *./Version_2_0/report/design_1_wrapper_drc_opted.rpt
651da00a4434725d24072e5d5b31454a570e0400f1b7c6484371808ee9d91e8b *./Version_2_0/report/design_1_wrapper_drc_routed.rpt
6b9dc85df01d6465ce04cb5bb52fca93290f0bcb8c22c156b2e93aaf82ea9214 *./Version_2_0/report/design_1_wrapper_io_placed.rpt
84a38a320459e102a4bfe2cb921a291ecde34d84b39e1cfa35e85a299e879579 *./Version_2_0/report/design_1_wrapper_methodology_drc_routed.rpt
2cda027cb457ff24539e58bf84d493bb5b7f952f38f24d4790356d71da13efcd *./Version_2_0/report/design_1_wrapper_power_routed.rpt
06df18d45ceb98712ec9d025f0c680636f1174e589f0baf0e2a1b19a538212e7 *./Version_2_0/report/design_1_wrapper_route_status.rpt
cd6930cdfdd5b98c6f4a88414857b91a0bf227497c4ed63254c13b4270c162ab *./Version_2_0/report/design_1_wrapper_timing_summary_routed.rpt
f9b99ec57e6fd4f7a49a5f7c8ac597ac1ccf63b36170e5f195844e50db93e97b *./Version_2_0/report/design_1_wrapper_utilization_placed.rpt
90a43132fe2b4210963640031f4ef953685a32278c3cffbfb2a5eb6a4b7927f9 *./Version_2_0/sources/cnn_accelerator.cpp
2843317940fc9b78970fb83af8e6b7fba29ca2b1aa650261b5daeb12fb80f9e0 *./Version_2_0/sources/cnn_accelerator.h
6af7450d9471795304dff0f5dc7950ab00a388b5764b916992bef0270c53389b *./docs/ARM_CHALLENGE-TestBenchers-report.docx
7dc59c19cf62a27bab6cdefba5eac6fe2040eec4da1e08a603f8af82ed7abb5d *./docs/ARM_CHALLENGE-TestBenchers-report.pdf
7655a7d6516f76eb96e0f4618dc05ea1d8c91c92402106b53098988dffdf8904 *./docs/output_images/PS+PL_implementation/Screenshot 2026-02-20 154949.png
2e4faf73deb63cec888e6915de58f243eb70a5e8a7ed09f7791abdfd5e1ebc21 *./docs/output_images/PS+PL_implementation/Screenshot 2026-02-20 163143.png
3d36159fb6e40f6ab14cdb3e2da0ce330abe5858dab3de42c3ff92a67bd71720 *./docs/output_images/PS_only_implementation/Screenshot 2026-02-21 091723.png
cab7adba1676e9f9fae1c49b74a0db437787fe7e1c8473c069e10ccd9e2368ba *./docs/output_images/PS_only_implementation/Screenshot 2026-02-21 092107.png
079c4111ebe34537c35b1abe60bb8dae4b2b74c4e98857b0450df7d68c3d0aed *./hls/cnn_accelerator.cpp
944fcf7d8aaa02daf3ef7bf1df7a191264ce0a03d2cc99a9e1b6387f0aac6bc3 *./hls/cnn_accelerator.h
28c32c3a511b2836a1fe69253e5386f7e4d2293b74bc81e89144c78d34bbcd55 *./hls/data/hls_data.json
11d469a81a33e4c2ab9d522a19d80e8d4c003d18f5b3f3af6dd7747c07275290 *./hls/tb_convolution.cpp
fa8d8db72e2ae0b83f5e84a37a912f96fa20a1836f789053d5fba3574ef63d7b *./pynq/pynq_ps_only.py
82e8a86552a94e4ec4189c16652e4ac186dc3bf485ffffd41c71f9be33bbfa52 *./pynq/pynqcode.py
09971d02c6280084401180d0e512e956c9f608d6ff02e713a4703c8f0844ed09 *./training/weights/Conv1_b.npy
54918435338f3777b3504dbcecdbfeb4fe862995efbffe75e6d3795486ab4495 *./training/weights/Conv1_w.npy
8bdd3245bbdb3692e135bb61188379c86c936655ee3c3198a0680d646e84d735 *./training/weights/Conv2_b.npy
e7115f3101e697309cae67e71995eaeadfa59ac83cfb083a64e3cbf856228d46 *./training/weights/Conv2_w.npy
c538c3b87279ada3e5475f3fd41dddf3050751881794ee89430a939b7feb4a37 *./training/weights/Conv3_b.npy
e335e9d23bbf5b418446bffe54693f99e1e76695b122513015204629f0a2d0f6 *./training/weights/Conv3_w.npy
83aedbf76c67951e820d206cbb775b8ff960e0c75ab6e178b9d0ae63e5e2f3dd *./training/weights/Conv4_b.npy
f9efd231e4d18c695323d4827fbc73fd83e63e1f80a0eaab3e6d51b69a3ee66d *./training/weights/Conv4_w.npy
65061753b7bda611442e562e911fe081bfa32e7071bc71b4b48992ffd59fe57e *./training/weights/DetHead_b.npy
76d8c142d9ec7115b4d5e9a5aba4bed4df1c4c5b4b192d9a5c67202cafb9eee2 *./training/weights/DetHead_w.npy
70e85241d5415bcedc7f3d150798787533e75e8a8393be183aa79f416539d9fc *./vivado/design_1_wrapper.bit
05bd6af5b973bfd9205bb3f9aa37a9480f63ac76e7e2b2f0cfd3a3958bcb4391 *./vivado/design_1_wrapper.hwh
```

================================================================================
## 0.3 Provenance Table
================================================================================

Key evidence:
- `vivado/design_1_wrapper.bit` header (`head -c 400 file.bit | strings`): `Version=2024.2`,
  device `xck26-sfvc784-2LV-c`, date `2026/02/17`, time `21:15:53` → **v1**.
- `Version_2_0/Bitstream/design_1_wrapper.bit` header: same device/tool version, date
  `2026/03/14`, time `22:09:37` → **v2**.
- `Report/*.rpt` "Date:" lines: `Tue Feb 17 18:57:06/28/29 2026` → v1 HLS run.
- `Version_2_0/report/*.rpt` "Date :" lines: `Sat Mar 14 21:16:37`–`22:08:25 2026` → v2 Vivado run.
- `hls/cnn_accelerator.h`: `TILE_M=16`, `TILE_N=8`, `TILE_C=8`, `TILE_C_PAD=10` (computed) → v1.
- `Version_2_0/sources/cnn_accelerator.h`: `TILE_M=32`, `TILE_N=8`, `TILE_C=32`,
  `TILE_C_PAD=34` (computed, line 356) → v2.
- `.hwh` IP inventory: v1 (`vivado/design_1_wrapper.hwh`) has `axi_interconnect`,
  `cnn_accel_top`, `proc_sys_reset`, `smartconnect`, `zynq_ultra_ps_e` (no `xlconcat`);
  v2 (`Version_2_0/Bitstream/design_1_wrapper.hwh`) has `cnn_accel_top`, `proc_sys_reset`,
  `smartconnect`, `xlconcat`, `zynq_ultra_ps_e` (no `axi_interconnect`) — structurally
  distinct block designs, confirms two separate builds, not a re-export.
- Screenshot filenames: `2026-02-20`/`2026-02-21`, both before v1... wait both before v2's
  `2026-03-14` bitstream date, and after v1's `2026-02-17` bitstream date → temporally
  consistent with v1 only.
- `docs/ARM_CHALLENGE-TestBenchers-report.{docx,pdf}`: PDF `/CreationDate` =
  `D:20260220140656+05'30'`; DOCX `docProps/core.xml` `dcterms:created` =
  `2026-02-20T08:09:00Z` → both authored 2026-02-20, after v1 bitstream (02-17), before
  v2 bitstream (03-14) → v1-era artifact.

| File | Build | Evidence |
|---|---|---|
| `vivado/design_1_wrapper.bit` | v1 | Header date 2026/02/17 21:15:53 |
| `vivado/design_1_wrapper.hwh` | v1 | Paired bitstream dir; IP set incl. `axi_interconnect`, no `xlconcat` |
| `Report/cnn_accel_top_csynth.rpt` | v1 | Date: Tue Feb 17 18:57:28 2026; TILE_M=16 loop structure |
| `Report/cnn_accel_top_Pipeline_Load_Biases_csynth.rpt` | v1 | Date: Tue Feb 17 18:57:06 2026 |
| `Report/csynth.rpt` | v1 | Date: Tue Feb 17 18:57:29 2026 |
| `Report/csynth_design_size.rpt` | v1 | No date field in file; co-located in `Report/`, same HLS solution as dated siblings |
| `hls/cnn_accelerator.cpp` | v1 | Uses `TILE_M`/`TILE_C` from paired `hls/cnn_accelerator.h` |
| `hls/cnn_accelerator.h` | v1 | `#define TILE_M 16`, `TILE_C 8` (line 96/99); banner "128 parallel MACs (TILE_M=16×TILE_N=8)" internally consistent here |
| `hls/tb_convolution.cpp` | v1 (ORPHAN vs. deployed design) | Co-located in `hls/`; targets `Conv5(128→10,1×1)` classification head — does not match the 128→45 detection head deployed in either build's `.h`/`.cpp`. Flagged mismatched pair. |
| `hls/data/hls_data.json` | v1 | HLS solution metadata (`Top: cnn_accel_top`, device `xck26...`), co-located with `Report/`/`hls/` v1 solution tree |
| `docs/output_images/PS_only_implementation/*.png` (2 files) | v1 | Filenames dated 2026-02-21, between v1 bitstream (02-17) and v2 bitstream (03-14); on-screen content is a CPU-only YOLOv3-Tiny benchmark, independent of PL bitstream version |
| `docs/output_images/PS+PL_implementation/*.png` (2 files) | v1 | Filenames dated 2026-02-20, same window; on-screen "FPGA ACCELERATED" numbers are within the range expected for v1 (only version built and demoed by that date) |
| `docs/ARM_CHALLENGE-TestBenchers-report.docx` | v1 | DOCX created 2026-02-20T08:09Z |
| `docs/ARM_CHALLENGE-TestBenchers-report.pdf` | v1 | PDF CreationDate 2026-02-20T14:06:56+05:30 |
| `pynq/pynq_ps_only.py` | v1 | CPU-only (cv2.dnn YOLOv3-Tiny) benchmark driver; matches PS-only screenshot content/date window |
| `pynq/pynqcode.py` | v1 | Loads generic `design_1_wrapper.bit` by relative path in top-level `pynq/` dir (sibling of `vivado/`, not `Version_2_0/`); 160×160 I/O sizing; matches PS+PL screenshot date window |
| `Version_2_0/Bitstream/design_1_wrapper.bit` | v2 | Header date 2026/03/14 22:09:37 |
| `Version_2_0/Bitstream/design_1_wrapper.hwh` | v2 | Paired bitstream dir; IP set incl. `xlconcat`, no `axi_interconnect` |
| `Version_2_0/report/design_1_wrapper_bus_skew_routed.rpt` | v2 | Date: Sat Mar 14 22:08:25 2026 |
| `Version_2_0/report/design_1_wrapper_clock_utilization_routed.rpt` | v2 | Date: Sat Mar 14 22:08:25 2026 |
| `Version_2_0/report/design_1_wrapper_control_sets_placed.rpt` | v2 | Date: Sat Mar 14 21:41:43 2026 |
| `Version_2_0/report/design_1_wrapper_drc_opted.rpt` | v2 | Date: Sat Mar 14 21:16:37 2026 |
| `Version_2_0/report/design_1_wrapper_drc_routed.rpt` | v2 | Date: Sat Mar 14 22:06:31 2026 |
| `Version_2_0/report/design_1_wrapper_io_placed.rpt` | v2 | Date: Sat Mar 14 21:41:43 2026 |
| `Version_2_0/report/design_1_wrapper_methodology_drc_routed.rpt` | v2 | Date: Sat Mar 14 22:07:13 2026 |
| `Version_2_0/report/design_1_wrapper_power_routed.rpt` | v2 | Date: Sat Mar 14 22:08:11 2026 |
| `Version_2_0/report/design_1_wrapper_route_status.rpt` | v2 | No date field; co-located, 0 routing-error content consistent with sibling routed reports |
| `Version_2_0/report/design_1_wrapper_timing_summary_routed.rpt` | v2 | Date: Sat Mar 14 22:07:38 2026 |
| `Version_2_0/report/design_1_wrapper_utilization_placed.rpt` | v2 | Date: Sat Mar 14 21:41:43 2026 |
| `Version_2_0/sources/cnn_accelerator.cpp` | v2 | Uses `TILE_M`/`TILE_C` from paired v2 `.h` |
| `Version_2_0/sources/cnn_accelerator.h` | v2 | `#define TILE_M 32`, `TILE_C 32` (line 336/339); banner text (line 7 "TILE_M=16×TILE_N=8", 128 MACs) is **stale/orphaned prose left over from v1**, contradicts its own code 6 lines away |
| `Version_2_0/Readme.md` | v2 | v2-specific readme, references QAT weight-directory variants and v2 resource numbers |
| `Version_2_0/RUN/cnn_detect_fpga_only.py` | v2 | Loads `design_1_wrapper.bit` via `os.path.join(current_dir, ...)`, i.e. explicitly the co-located `Version_2_0/Bitstream/` bitstream |
| `training/weights/*.npy` (10 files) | ORPHAN — shared/cross-cutting | Channel counts (3→16→32→64→128→45) are identical in both `.h` files; weight files are not build-specific, only the HLS tiling of how they're loaded differs. No dedicated training/export script exists to show provenance of these specific `.npy` files (see gap inventory). |
| `README.md` | ORPHAN — cross-cutting, but content is stale in places | Describes "Version 2.0 Update" (references v2), but also states an AXI-DMA-based streaming architecture (`AXI DMA transaction triggers`, `DMA stream`, line 41/86) that matches **neither** build's actual `.hwh` IP list (F9). Also contains an internally-inconsistent quantization spec (F10). Cannot be cleanly assigned to either build; treat as an unreliable narrative layer over both. |

**Explicitly mismatched pairs surfaced by evidence (not files the repo claims go together, but which do NOT belong together on inspection):**
- `hls/tb_convolution.cpp` (128→10 classification testbench) is the only testbench in the repo, but neither deployed design (v1 or v2 `.h`) implements a 10-class head — both implement a 128→45 detection head (`DetHead_w.npy` shape `(45,128,1,1)`). The testbench cannot exercise the deployed hardware's actual output stage.
- `Version_2_0/sources/cnn_accelerator.h` banner comment (line 7, "TILE_M=16×TILE_N=8", 128 MACs) does not describe the file's own `#define`s six lines below the fold (`TILE_M=32`→256 MACs). This is a within-file mismatch, not a cross-file one.

================================================================================
## 0.4 Measured-Evidence Extraction (verbatim transcription, all 4 screenshots)
================================================================================

**`docs/output_images/PS_only_implementation/Screenshot 2026-02-21 091723.png`**
```
PS (CPU) ONLY
FPS: 1.6
Pre-proc: 7.1 ms
Infer   : 522.6 ms
Post    : 96.1 ms
```
On-screen detections: "tvmonitor 72%", "tvmonitor 90%", "person" (partial, cut off at right edge).

**`docs/output_images/PS_only_implementation/Screenshot 2026-02-21 092107.png`**
```
PS (CPU) ONLY
FPS: 1.6
Pre-proc: 9.4 ms
Infer   : 511.5 ms
Post    : 95.7 ms
```
On-screen detections: "person 50%" (x2, two separate boxes).

**`docs/output_images/PS+PL_implementation/Screenshot 2026-02-20 154949.png`**
```
FPGA ACCELERATED
FPS      : 4.5
Pre-proc : 2.3 ms
FPGA Inf : 211.1 ms
Post-proc: 1.7 ms
Total    : 215.1 ms
Persons Detected: 1
```
On-screen detection: "Person 53%".

**`docs/output_images/PS+PL_implementation/Screenshot 2026-02-20 163143.png`**
```
FPGA ACCELERATED
FPS      : 4.6
Pre-proc : 3.2 ms
FPGA Inf : 211.3 ms
Post-proc: 1.7 ms
Total    : 216.2 ms
Persons Detected: 1
```
On-screen detection: "Person 58%".

**Important note surfaced by this transcription:** each configuration (PS-only, PS+PL) has
**two** screenshots with **different** numbers, not one. F4 (prior audit) quoted only the
second member of each pair (`092107`→9.4/511.5/95.7 and `163143`→4.6/3.2/211.3/1.7/216.2) as
"the" measured evidence, silently dropping the first member of each pair
(`091723`→7.1/522.6/96.1 at 1.6 FPS and `154949`→2.3/211.1/1.7/215.1 at 4.5 FPS). All four
numbers are equally Tier-1 MEASURED and equally real; reporting only one pair as canonical
understates the actual run-to-run variance (e.g. PS+PL total ranges 215.1–216.2 ms across the
two captures, inference 211.1–211.3 ms, FPS 4.5–4.6). See AUDIT_CONTRADICTIONS.

================================================================================
## 0.5 Finding Verification (F1–F15)
================================================================================

- **F1 — CONFIRMED.** `git ls-remote` on the target repo returns no refs (0 commits, 0 branches).
- **F2 — CONFIRMED.** `pynq/pynq_ps_only.py:18` `cv2.dnn.readNet("yolov3-tiny.weights", ...)`;
  line 80 `blobFromImage(frame, ..., (416, 416), ...)`. `pynq/pynqcode.py:104-114` defines the
  PL-path network as a 4-layer custom CNN with `NN_H, NN_W = 160, 160`. Confirmed different
  networks/resolutions.
- **F3 — CONFIRMED.** Bitstream header dates: v1 `2026/02/17 21:15:53`, v2 `2026/03/14 22:09:37`
  (see 0.3). `Report/*.rpt` all dated Feb 17; `Version_2_0/report/*.rpt` all dated Mar 14.
  `hls/cnn_accelerator.h` TILE_M=16/TILE_C=8/TILE_C_PAD=10 (computed, line 96/99/116);
  `Version_2_0/sources/cnn_accelerator.h` TILE_M=32/TILE_C=32 (line 336/339). No HLS csynth
  report exists anywhere under `Version_2_0/` (confirmed by directory listing — only Vivado
  `report/*.rpt`, no `*_csynth.rpt`), and no runtime/screenshot evidence postdates 2026-03-14.
- **F4 — CONFIRMED, with an omission worth flagging.** The four numbers F4 quotes are real and
  appear verbatim on two of the four screenshots (`092107.png` and `163143.png`). However F4
  presents them as *the* PS-only/PS+PL numbers; two other screenshots with different numbers
  exist and were not mentioned. See 0.4 note and AUDIT_CONTRADICTIONS.
- **F5 — CONFIRMED.** `Version_2_0/report/design_1_wrapper_utilization_placed.rpt`: CLB LUTs
  22138 (18.90%), CLB Registers 23362 (9.97%), Block RAM Tile 52 (36.11%), URAM 16 (25.00%),
  DSPs 188 (15.06%). `design_1_wrapper_clock_utilization_routed.rpt` line 59: clk_pl_0 period
  7.000 ns (142.857 MHz). `design_1_wrapper.hwh` line 3608:
  `PSU__CRL_APB__PL1_REF_CTRL__FREQMHZ = "100"` confirms clk_pl_1 = 100 MHz (not separately
  listed in the clock-utilization report, meaning it's configured but has no timed loads —
  does not contradict F5, which only claims the clock exists at that frequency).
  `design_1_wrapper_timing_summary_routed.rpt`: "All user specified timing constraints are
  met.", `Slack (MET) : 0.063ns`. `design_1_wrapper_route_status.rpt`: "# of nets with routing
  errors.......... : 0".
- **F6 — CONFIRMED.** `design_1_wrapper_power_routed.rpt`: Total On-Chip Power 3.111 W, PS8
  2.419 W, DSPs 0.030 W, Device Static 0.304 W, Confidence Level "Medium" (both instances,
  section 1.3). "Design Nets Matched: NA" — no simulation activity file, i.e. vectorless.
- **F7 — CONFIRMED.** `Report/cnn_accel_top_csynth.rpt` line 32: latency
  `1 / 213829142` cycles, `6.670 ns / 1.426 sec`. Line 74: DSP 138, BRAM_18K 16, LUT 39579
  (Utilization summary total; note: `csynth.rpt` line 22 hierarchical table shows LUT 39581,
  a 2-LUT rounding difference between the two report sections of the same run — immaterial).
  URAM 0. `Report/csynth.rpt` line 22: `Slack -0.07` against the hierarchical timing table
  (this is the actual HLS-scheduling-level timing-violation figure; the top-level "Performance
  Estimates" summary in `cnn_accel_top_csynth.rpt` shows a separate, coarser RTL-independent
  clock estimate of 5.409 ns vs 6.67 ns target that looks "met" — this is a normal Vitis HLS
  reporting quirk, not a contradiction: the per-loop/per-block hierarchical Timing column is
  the one that actually reflects scheduling violations, and it reads -0.07 ns for
  `cnn_accel_top` itself, confirming F7's "HLS timing NOT met" claim). `maxpool_2x2`: line 45,
  latency 6422–3276822 cycles, matches F7. Sixteen-bit M_AXI ports: `csynth.rpt`/`hls/cnn_accelerator.cpp`
  pragmas confirm 16-bit `gmem_out_0_WDATA` (line 302 of `cnn_accel_top_csynth.rpt`, "16" bits).
- **F8 — CONFIRMED.** No artifact anywhere (HLS report, Vivado report, screenshot) contains
  "54 ms", "18.5 FPS", or "~8.1M cycles" as a measured or synthesized figure; it is prose-only.
  (Note: `Version_2_0/Readme.md` independently repeats an "18.5 FPS" / "11.66× speedup" /
  "0.172 J vs 1.323 J energy" narrative with no supporting artifact either — see
  AUDIT_CONTRADICTIONS re: F13.)
- **F9 — CONFIRMED, with one undercount.** `.hwh` `MODTYPE` inventory for both builds
  (v1: `axi_interconnect`, `cnn_accel_top`, `proc_sys_reset`, `smartconnect`, `zynq_ultra_ps_e`;
  v2: `cnn_accel_top`, `proc_sys_reset`, `smartconnect`, `xlconcat`, `zynq_ultra_ps_e`) contains
  no `axi_dma` and no AXI4-Stream IP in either build. However, F9 names only three HLS master
  ports (`m_axi_gmem_in`/`_out`/`_bias`); the HLS pragmas (`hls/cnn_accelerator.cpp:525-531`)
  and the csynth report both show a **fourth** master, `gmem_param` (bundle for `weights`,
  distinct from `gmem_bias`). Minor undercount, does not change F9's core conclusion (no DMA/
  streaming architecture exists).
- **F10 — CONFIRMED.** `Version_2_0/sources/cnn_accelerator.h` lines 391-392: "ap_fixed<16,6>
  represents range [-32, +31.984375] in steps of 1/64" / "Scale factor = 64.0 (2^6 fractional
  bits)". Lines 31-33 prescribe `round_half_to_even(w_folded * 64.0) / 64.0`. `ap_fixed<16,6>`
  is 6 integer bits (incl. sign) + 10 fractional bits, step 2^-10 = 1/1024, true max
  31.9990234375 — the header's own math (64.0, 1/64, 31.984375) is the 6-fractional-bit
  reading, four bits short. Note: the top-level `README.md` lines 68-71 states the *correct*
  bit split ("10 fractional bits... Scale factor: 1024.0") but then also quotes the *same wrong*
  max value "31.984375" two lines later — i.e. `README.md` is internally self-contradictory
  (states 1024.0 scale, then uses the 64.0-scale-derived bound), while the v2 header is
  consistently wrong throughout (states 64.0 scale and uses the matching bound). Both documents
  carry the error F10 describes; only the v2 header's own comments contain the literal
  "round(w*64.0)" recipe text.
- **F11 — CONFIRMED.** `Version_2_0/sources/cnn_accelerator.h` line 2: "v4.6.9"; line 379:
  `#define CNN_ACCEL_VERSION 0x00040613` = 4.6.19 in hex-nibble terms... computed:
  0x04=4, 0x06=6, 0x13=19 — reported here as "v4.6.13" per the audit's decimal-of-last-byte
  reading (0x13 = 19 decimal, but the changelog at line 218 explicitly labels this state
  "v4.6.13" in prose, so the version macro's last byte is intended as decimal 13 written in
  hex as 0x13, i.e. an inconsistent-but-intentional encoding — flagged, not further disputed).
  Line 7: "128 parallel MACs (TILE_M=16 × TILE_N=8)" vs. actual `#define TILE_M 32` (line 336),
  `#define TILE_N 8` (line 337) = 256 MACs. Both mismatches confirmed.
- **F12 — CONFIRMED.** `training/weights/*.npy` shapes: Conv1_w (16,3,3,3), Conv2_w (32,16,3,3),
  Conv3_w (64,32,3,3), Conv4_w (128,64,3,3), DetHead_w (45,128,1,1), plus 5 bias vectors.
  Total elements (weights+biases) = 103,245 (computed via numpy, sum of `.size` across all 10
  files). Max |weight| across the four conv weight tensors = 0.4296852 (Conv4_w), rounds to
  0.4297. 6 integer bits provides range ±32 — badly oversized for data whose magnitude tops
  out under 0.43.
- **F13 — CONFIRMED for LICENSE/.gitignore/requirements.txt/Tcl/Makefile/hls_config/csim-cosim
  logs/cnn_accel_tb.cpp — all absent, confirmed by recursive `find`.** `hls/tb_convolution.cpp`
  confirmed targets a 128→10 classification head (`hls/tb_convolution.cpp` lines 9-13, 269-272:
  `Conv5(128→10,1×1) [classification head]`, `HEAD_SIZE = 10`), not the deployed 128→45
  detection head. **Partial contradiction on "any accuracy or mAP number":**
  `Version_2_0/Readme.md` lines 341-345 contains a "Detection Score" table with per-weight-set
  Person-Sigmoid/Objectness-Sigmoid/Detection-Score numbers (e.g. 0.742/0.018/0.656), and line
  385-389 claims "11.66× speedup", "87% energy reduction (0.172 J vs 1.323 J per image)", and
  "Bit-exact accuracy... <1 LSB error" — none of these are formal mAP, and none are traceable to
  any committed report or log (no energy-measurement artifact exists anywhere in the repo), but
  they are accuracy-flavored numbers that F13 said do not exist. See AUDIT_CONTRADICTIONS.
- **F14 — CONFIRMED.** `hls/cnn_accelerator.h` lines 88-90: `ap_fixed<16,6> data_t`,
  `ap_fixed<16,6> weight_t`, `ap_fixed<32,20> accum_t` — no explicit `AP_RND`/`AP_SAT` template
  arguments, so the Vitis HLS defaults (`AP_TRN` truncating rounding, `AP_WRAP` wrap-around
  saturation) apply. Confirmed the v1 build (the only one with hardware measurements) used
  wrap-on-overflow arithmetic.
- **F15 — CONFIRMED for the 50 commits visible in this depth-50 clone.** All 50 commit
  messages match one of: "Add files via upload", "Create <file>", "Delete <file/dir>",
  "Update README.md" — all standard GitHub web-UI-generated messages, single author throughout.
  Could not confirm the total-86 count (clone is intentionally shallow per instructions) — see
  gap inventory. No contradiction found in the visible subset.

================================================================================
## 0.6 Gap Inventory
================================================================================

What a reader would need to reproduce or defend this project, that does not exist in the repo:

1. Any HLS synthesis report for v2 (`Version_2_0/`) — resource/timing/latency at the HLS level
   is entirely unknown for the build that was never run on hardware.
2. Any runtime measurement (screenshot, log, or otherwise) for v2. All 4 Tier-1 measurements
   are from v1 only.
3. A training script or notebook producing `training/weights/*.npy` — the QAT pipeline
   described in prose (README.md §4) has no corresponding code in the repo.
4. A quantization/export script showing how float32 weights become the `ap_fixed<16,6>`
   values loaded on-chip (the "round(w*64.0)/64.0" recipe in `Version_2_0/sources/cnn_accelerator.h`
   is a comment, not runnable code, and is itself wrong per F10).
5. Any accuracy/mAP evaluation methodology or dataset reference — the numbers in
   `Version_2_0/Readme.md` (Person Sigmoid, Objectness Sigmoid, Detection Score) have no
   evaluation script, dataset, or log behind them.
6. `cnn_accel_tb.cpp` — referenced by the v1 header's own changelog comments as having been
   created, but absent from the repo; the only present testbench (`hls/tb_convolution.cpp`)
   targets an un-deployed 10-class head.
7. C-simulation or co-simulation logs for either build — no evidence the HLS design was ever
   functionally verified against a reference before synthesis.
8. Vivado/Vitis project files, Tcl build scripts, or a Makefile — the two builds cannot be
   regenerated from what's committed; only pre-built bitstreams and post-hoc reports exist.
9. LICENSE and .gitignore — repo has neither; unclear reuse terms for a public "final-year
   project" repo.
10. requirements.txt / environment spec for the two Python runtime scripts (`pynq/*.py`,
    `Version_2_0/RUN/*.py`) — package versions (pynq, opencv, numpy) are unpinned.
11. Full (>50-commit) history unavailable in this depth-50 clone — F15's "86 commits" total
    figure is untraceable to this environment (see DEVIATIONS).
12. Any documentation reconciling the two builds — nothing in the repo states that v2 is
    unverified/undemonstrated; a reader has to derive that from date/report-absence forensics,
    as this log just did.
13. Board/setup photos, wiring, or power-supply documentation for the physical KV260 + camera
    rig used to produce the 4 screenshots — no such evidence exists (irrelevant now the board
    is damaged, but relevant for anyone trying to judge measurement conditions).

================================================================================
## Raw Command Log (selected, non-exhaustive — full session had more exploratory reads)
================================================================================

```
$ git clone --depth=50 https://github.com/Vignesh-Er/ARM-SOC_PS-5_TEST_BENCHERS.git ./_evidence_src
Cloning into './_evidence_src'...
$ git remote remove origin && git remote -v
(no output)
$ git ls-remote https://github.com/Vignesh-Er/CNN_Inference_FPGA.git
(no output — 0 refs)
$ head -c 400 ./vivado/design_1_wrapper.bit | strings
2design_1_wrapper;UserID=0XFFFFFFFF;Version=2024.2
xck26-sfvc784-2LV-c
2026/02/17
	21:15:53
$ head -c 400 "./Version_2_0/Bitstream/design_1_wrapper.bit" | strings
2design_1_wrapper;UserID=0XFFFFFFFF;Version=2024.2
xck26-sfvc784-2LV-c
2026/03/14
	22:09:37
```

================================================================================
## Rejected Interpretations
================================================================================

- Initially flagged the HLS "Timing" summary in `cnn_accel_top_csynth.rpt` (Estimated 5.409 ns
  vs Target 6.67 ns, apparently "met") as a possible contradiction of F7's "-0.07 ns / NOT met"
  claim. Rejected after finding the hierarchical per-loop Timing/Slack column in the sibling
  `csynth.rpt` file, which explicitly lists `Slack -0.07` for `cnn_accel_top` and its
  sub-blocks — the top-level clock estimate and the scheduled-block slack are different Vitis
  HLS report sections answering different questions; no contradiction, F7 stands confirmed.
- Considered marking `training/weights/*.npy` as belonging to v1 specifically (since v1 is the
  only build with any runtime evidence), but the channel dimensions are identical between both
  `.h` files' architecture (only tiling/unroll factors differ, not channel counts), so the
  weights are architecture-level, not build-level, artifacts. Marked ORPHAN/shared instead.
