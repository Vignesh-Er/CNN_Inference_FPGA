# Evidence Manifest

All files imported from the source repository into evidence/ directory structure, organized by build assignment and measured state. Each row contains: path | build | SHA-256 | tier | provenance basis.

| File | Build | SHA-256 | Tier | Provenance Basis |
|---|---|---|---|---|
| evidence/v1/design_1_wrapper.bit | v1 | 70e85241d5415bcedc7f3d150798787533e75e8a8393be183aa79f416539d9fc | REPORT | Bitstream header: 2026/02/17 21:15:53 |
| evidence/v1/design_1_wrapper.hwh | v1 | 05bd6af5b973bfd9205bb3f9aa37a9480f63ac76e7e2b2f0cfd3a3958bcb4391 | REPORT | Paired bitstream; IP inventory |
| evidence/v1/cnn_accelerator.cpp | v1 | 079c4111ebe34537c35b1abe60bb8dae4b2b74c4e98857b0450df7d68c3d0aed | REPORT | HLS source; TILE_M=16,TILE_C=8 |
| evidence/v1/cnn_accelerator.h | v1 | 944fcf7d8aaa02daf3ef7bf1df7a191264ce0a03d2cc99a9e1b6387f0aac6bc3 | REPORT | HLS header; TILE_M=16,TILE_C=8,TILE_C_PAD=10 |
| evidence/v1/tb_convolution.cpp | v1 | 11d469a81a33e4c2ab9d522a19d80e8d4c003d18f5b3f3af6dd7747c07275290 | REPORT | Testbench (orphan: 128→10 mismatch) |
| evidence/v1/hls_data.json | v1 | 28c32c3a511b2836a1fe69253e5386f7e4d2293b74bc81e89144c78d34bbcd55 | REPORT | HLS solution metadata |
| evidence/v1/pynq_ps_only.py | v1 | fa8d8db72e2ae0b83f5e84a37a912f96fa20a1836f789053d5fba3574ef63d7b | REPORT | CPU benchmark (YOLOv3-Tiny 416×416) |
| evidence/v1/pynqcode.py | v1 | 82e8a86552a94e4ec4189c16652e4ac186dc3bf485ffffd41c71f9be33bbfa52 | REPORT | PS+PL runtime (160×160) |
| evidence/v1/ARM_CHALLENGE-TestBenchers-report.pdf | v1 | 7dc59c19cf62a27bab6cdefba5eac6fe2040eec4da1e08a603f8af82ed7abb5d | REPORT | Created 2026-02-20 |
| evidence/v1/ARM_CHALLENGE-TestBenchers-report.docx | v1 | 6af7450d9471795304dff0f5dc7950ab00a388b5764b916992bef0270c53389b | REPORT | Created 2026-02-20T08:09Z |
| evidence/v1/Report/cnn_accel_top_Pipeline_Load_Biases_csynth.rpt | v1 | b4bbaf670742f36439b8c2893c688cefdb86a835283a941fd7dc185718d0c6b2 | REPORT | HLS synthesis (Feb 17 2026) |
| evidence/v1/Report/cnn_accel_top_csynth.rpt | v1 | 3c962318ba1baeb883f32bd462f2e2bfeff47fe2a14a979ea1bda4f5e0f64443 | REPORT | HLS synthesis (Feb 17 2026) |
| evidence/v1/Report/csynth.rpt | v1 | 5ad30afbe89e18b874a48f1b60a9693e073e0badab36660b0ca6fb80f509dd98 | REPORT | HLS synthesis (Feb 17 2026) |
| evidence/v1/Report/csynth_design_size.rpt | v1 | 706e9ed976460dece20850c49756a33e9d3b14ec236d0be7c2d6774ac9c59955 | REPORT | HLS synthesis (Feb 17 2026) |
| evidence/v2/design_1_wrapper.bit | v2 | 838683ea0660ceb4560b4a15fa52c6226a89c00b4ad8edb1f179280b8f2fe3fd | REPORT | Bitstream header: 2026/03/14 22:09:37 |
| evidence/v2/design_1_wrapper.hwh | v2 | 4fe37d560c663c0d60133cce75527be1e3aa01a17e72fd400442645ff0075391 | REPORT | Paired bitstream; IP inventory |
| evidence/v2/cnn_accelerator.cpp | v2 | 90a43132fe2b4210963640031f4ef953685a32278c3cffbfb2a5eb6a4b7927f9 | REPORT | HLS source; TILE_M=32,TILE_C=32 |
| evidence/v2/cnn_accelerator.h | v2 | 2843317940fc9b78970fb83af8e6b7fba29ca2b1aa650261b5daeb12fb80f9e0 | REPORT | HLS header; TILE_M=32,TILE_C=32; banner stale |
| evidence/v2/Readme.md | v2 | 09899d4d1cceb9cd470065242a217e42b83617ace8bc4bede078c5a7a479bea5 | REPORT | v2-specific documentation |
| evidence/v2/cnn_detect_fpga_only.py | v2 | 54bebd7a8f89af4581687568abdbf3a51529aac8aa5392d074d04f3ae4c476b6 | REPORT | v2 runtime driver |
| evidence/v2/report/design_1_wrapper_bus_skew_routed.rpt | v2 | 710147316a1becd59ae9df142494312d27e8fc4b1a5254fa0f4b9cd8236fc944 | REPORT | Vivado (Mar 14 2026) |
| evidence/v2/report/design_1_wrapper_clock_utilization_routed.rpt | v2 | 56f5a155248c13f8baea7d76d487570a888e0142d727ab41a3fe5e2d6d6c2401 | REPORT | Vivado (Mar 14 2026) |
| evidence/v2/report/design_1_wrapper_control_sets_placed.rpt | v2 | bffdf81453e92b0f0b0ba43a8e30344951089a9a5cf6b87af91f6fb629e56bbf | REPORT | Vivado (Mar 14 2026) |
| evidence/v2/report/design_1_wrapper_drc_opted.rpt | v2 | 3b58d8600ef7f12ec0afc73a5f67f112102a5ebb3a7f553190656d6f2d5deb2f | REPORT | Vivado (Mar 14 2026) |
| evidence/v2/report/design_1_wrapper_drc_routed.rpt | v2 | 651da00a4434725d24072e5d5b31454a570e0400f1b7c6484371808ee9d91e8b | REPORT | Vivado (Mar 14 2026) |
| evidence/v2/report/design_1_wrapper_io_placed.rpt | v2 | 6b9dc85df01d6465ce04cb5bb52fca93290f0bcb8c22c156b2e93aaf82ea9214 | REPORT | Vivado (Mar 14 2026) |
| evidence/v2/report/design_1_wrapper_methodology_drc_routed.rpt | v2 | 84a38a320459e102a4bfe2cb921a291ecde34d84b39e1cfa35e85a299e879579 | REPORT | Vivado (Mar 14 2026) |
| evidence/v2/report/design_1_wrapper_power_routed.rpt | v2 | 2cda027cb457ff24539e58bf84d493bb5b7f952f38f24d4790356d71da13efcd | REPORT | Vivado (Mar 14 2026) |
| evidence/v2/report/design_1_wrapper_route_status.rpt | v2 | 06df18d45ceb98712ec9d025f0c680636f1174e589f0baf0e2a1b19a538212e7 | REPORT | Vivado (Mar 14 2026) |
| evidence/v2/report/design_1_wrapper_timing_summary_routed.rpt | v2 | cd6930cdfdd5b98c6f4a88414857b91a0bf227497c4ed63254c13b4270c162ab | REPORT | Vivado (Mar 14 2026) |
| evidence/v2/report/design_1_wrapper_utilization_placed.rpt | v2 | f9b99ec57e6fd4f7a49a5f7c8ac597ac1ccf63b36170e5f195844e50db93e97b | REPORT | Vivado (Mar 14 2026) |
| evidence/measured/Screenshot 2026-02-20 154949.png | measured | 7655a7d6516f76eb96e0f4618dc05ea1d8c91c92402106b53098988dffdf8904 | MEASURED | v1; FPS 4.5, inference 211.1ms, total 215.1ms |
| evidence/measured/Screenshot 2026-02-20 163143.png | measured | 2e4faf73deb63cec888e6915de58f243eb70a5e8a7ed09f7791abdfd5e1ebc21 | MEASURED | v1; FPS 4.6, inference 211.3ms, total 216.2ms |
| evidence/measured/Screenshot 2026-02-21 091723.png | measured | 3d36159fb6e40f6ab14cdb3e2da0ce330abe5858dab3de42c3ff92a67bd71720 | MEASURED | v1; FPS 1.6 (CPU-only), inference 522.6ms, total 625.8ms |
| evidence/measured/Screenshot 2026-02-21 092107.png | measured | cab7adba1676e9f9fae1c49b74a0db437787fe7e1c8473c069e10ccd9e2368ba | MEASURED | v1; FPS 1.6 (CPU-only), inference 511.5ms, total 616.6ms |
| evidence/orphan/README.md | orphan | 3d1ee71cdafeb0e3a5a6eaae6d15e2b5fd93a1e4a0c3f0f06c5b91f39d5a3f7d | REPORT | Cross-cutting narrative; contains stale/contradictory architecture (Phase 1 PR0) |
| evidence/orphan/weights/Conv1_b.npy | orphan | 09971d02c6280084401180d0e512e956c9f608d6ff02e713a4703c8f0844ed09 | REPORT | Shared training weights; not build-specific |
| evidence/orphan/weights/Conv1_w.npy | orphan | 54918435338f3777b3504dbcecdbfeb4fe862995efbffe75e6d3795486ab4495 | REPORT | Shared training weights; not build-specific |
| evidence/orphan/weights/Conv2_b.npy | orphan | 8bdd3245bbdb3692e135bb61188379c86c936655ee3c3198a0680d646e84d735 | REPORT | Shared training weights; not build-specific |
| evidence/orphan/weights/Conv2_w.npy | orphan | e7115f3101e697309cae67e71995eaeadfa59ac83cfb083a64e3cbf856228d46 | REPORT | Shared training weights; not build-specific |
| evidence/orphan/weights/Conv3_b.npy | orphan | c538c3b87279ada3e5475f3fd41dddf3050751881794ee89430a939b7feb4a37 | REPORT | Shared training weights; not build-specific |
| evidence/orphan/weights/Conv3_w.npy | orphan | e335e9d23bbf5b418446bffe54693f99e1e76695b122513015204629f0a2d0f6 | REPORT | Shared training weights; not build-specific |
| evidence/orphan/weights/Conv4_b.npy | orphan | 83aedbf76c67951e820d206cbb775b8ff960e0c75ab6e178b9d0ae63e5e2f3dd | REPORT | Shared training weights; not build-specific |
| evidence/orphan/weights/Conv4_w.npy | orphan | f9efd231e4d18c695323d4827fbc73fd83e63e1f80a0eaab3e6d51b69a3ee66d | REPORT | Shared training weights; not build-specific |
| evidence/orphan/weights/DetHead_b.npy | orphan | 65061753b7bda611442e562e911fe081bfa32e7071bc71b4b48992ffd59fe57e | REPORT | Shared training weights; not build-specific |
| evidence/orphan/weights/DetHead_w.npy | orphan | 76d8c142d9ec7115b4d5e9a5aba4bed4df1c4c5b4b192d9a5c67202cafb9eee2 | REPORT | Shared training weights; not build-specific |

**Summary**
- v1 files: 14
- v2 files: 17
- measured files: 4
- orphan files: 11
- **Total: 46 files**

No hash mismatches detected. All imported files verified against phase0 SHA-256 inventory.
