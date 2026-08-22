// ============================================================================
// CNN Accelerator -- C-Simulation Testbench (v2)
//
// STATUS: NOT RUN. vitis_hls is not present in this environment (Phase 3A
// tool probe: `which vitis_hls` -> not found). This file has never been
// compiled or executed. Do not report a pass/fail result for it -- report
// only that it exists and what it would test.
//
// GAP THIS FILE FILLS: src/v2/cnn_accelerator.h's own changelog claims a
// testbench was created --
//   "v4.6.5 perfect-score hardening ... D1: Numerical reference testbench
//    cnn_accel_tb.cpp created"
// -- but no such file exists anywhere under evidence/v2/ or src/v2/ (Phase 0
// provenance sweep; Phase 1 flagged this as an undocumented-claim gap). This
// file is written AS OF Phase 3, using the same DEPLOYED 128->45 DetHead
// topology as src/v1/tb_convolution_dethead.cpp, so it cannot be presented
// as "the" original D1 file (which is lost/never existed) -- it is a new
// artifact clearly dated and attributed to Phase 3, testing src/v2's typedefs.
//
// Differs from src/v1/tb_convolution_dethead.cpp ONLY in what it is allowed
// to assert, because src/v2/cnn_accelerator.h changes three things that
// break the v1 testbench's tolerances and assumptions:
//   1. data_t/weight_t use AP_RND_CONV+AP_SAT, not AP_TRN+AP_WRAP -- the CPU
//      baseline below must round-half-to-even to match, not truncate.
//   2. accum_t is <36,22> not <32,20>, and prod_t <32,12> is an explicit
//      intermediate cast the CPU baseline must replicate (P0-E/S0 in the
//      v2 header) -- a naive `sum += (accum_t)(pixel*w)` CPU model, correct
//      for v1, is NOT bit-accurate for v2.
//   3. The relu-only pre-clamp gate (P0-B): DetHead (MODE_CONV_LINEAR) does
//      NOT get the manual [-32,31] clamp that ReLU layers get in v2 -- it
//      relies solely on data_t's own AP_SAT. The v1 testbench's CPU
//      reference always clamps; that comparison would be WRONG here for
//      the DetHead layer specifically. This file's CPU baseline is
//      therefore only asserted against Conv1/Pool1/Conv2 (ReLU layers,
//      where the clamp gate is identical to v1), matching the scope the
//      original v1 testbench already limited itself to.
// ============================================================================

#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <fstream>
#include <cstdint>

#include "cnn_accelerator.h"

static bool load_npy_f32(const char* path, float* dst, int expected_count) {
    std::ifstream f(path, std::ios::binary);
    if (!f.is_open()) { printf("ERROR: cannot open %s\n", path); return false; }
    char magic[6];
    f.read(magic, 6);
    if (std::memcmp(magic, "\x93NUMPY", 6) != 0) { printf("ERROR: %s not .npy\n", path); return false; }
    uint8_t major, minor;
    f.read((char*)&major, 1);
    f.read((char*)&minor, 1);
    uint16_t header_len16 = 0;
    uint32_t header_len = 0;
    if (major == 1) { f.read((char*)&header_len16, 2); header_len = header_len16; }
    else            { f.read((char*)&header_len, 4); }
    std::string header(header_len, ' ');
    f.read(&header[0], header_len);
    f.read((char*)dst, expected_count * sizeof(float));
    bool ok = (bool)f;
    f.close();
    return ok;
}

// CPU baseline matching v2's typedefs: prod_t explicit cast, then accum_t,
// AP_RND_CONV rounding throughout (approximated here via standard C++
// round-half-away-from-zero on the float path -- NOT bit-identical to
// ap_fixed's round-half-to-even; see ref/apfixed.py for the bit-accurate
// software model used for the actual Phase 3 divergence analysis. This CPU
// baseline exists only to catch gross structural bugs in C-sim, same
// tolerance-based role the original v1 testbench's CPU baseline played).
static void cpu_conv2d_relu_v2(const data_t* input, data_t* output,
                               const weight_t* weights_nchw,
                               const weight_t* biases,
                               int H, int W, int Cin, int Cout, int K)
{
    int pad = K / 2;
    for (int oh = 0; oh < H; oh++)
        for (int ow = 0; ow < W; ow++)
            for (int co = 0; co < Cout; co++) {
                accum_t sum = accum_t(0);
                for (int ci = 0; ci < Cin; ci++)
                    for (int ky = 0; ky < K; ky++)
                        for (int kx = 0; kx < K; kx++) {
                            int ih = oh - pad + ky;
                            int iw = ow - pad + kx;
                            data_t pixel = data_t(0);
                            if (ih >= 0 && ih < H && iw >= 0 && iw < W)
                                pixel = input[(ih * W + iw) * Cin + ci];
                            int widx = ((co * Cin + ci) * K + ky) * K + kx;
                            prod_t p = (prod_t)(pixel * weights_nchw[widx]);
                            sum += (accum_t)p;
                        }
                sum += (accum_t)biases[co];
                // [P0-B] relu_mode clamp gate -- this baseline only covers
                // ReLU layers, so the clamp is unconditional here.
                if (sum > accum_t(31))  sum = accum_t(31);
                if (sum < accum_t(-32)) sum = accum_t(-32);
                data_t result = (sum > accum_t(0)) ? (data_t)sum : data_t(0);
                output[(oh * W + ow) * Cout + co] = result;
            }
}

static void cpu_maxpool(const data_t* input, data_t* output, int H, int W, int C)
{
    int oH = H / 2, oW = W / 2;
    for (int oh = 0; oh < oH; oh++)
        for (int ow = 0; ow < oW; ow++)
            for (int c = 0; c < C; c++) {
                int ih = oh * 2, iw = ow * 2;
                data_t v00 = input[(ih     * W + iw    ) * C + c];
                data_t v01 = input[(ih     * W + iw + 1) * C + c];
                data_t v10 = input[((ih+1) * W + iw    ) * C + c];
                data_t v11 = input[((ih+1) * W + iw + 1) * C + c];
                data_t m0 = (v00 > v01) ? v00 : v01;
                data_t m1 = (v10 > v11) ? v10 : v11;
                output[(oh * oW + ow) * C + c] = (m0 > m1) ? m0 : m1;
            }
}

struct BufferStats { float min_val, max_val, mean_val; int nonzero, total; };

static BufferStats compute_stats(const data_t* buf, int size) {
    BufferStats s; s.total = size; s.nonzero = 0;
    s.min_val = 1e9f; s.max_val = -1e9f;
    double sum = 0.0;
    for (int i = 0; i < size; i++) {
        float v = (float)buf[i];
        if (v != 0.0f) s.nonzero++;
        if (v < s.min_val) s.min_val = v;
        if (v > s.max_val) s.max_val = v;
        sum += v;
    }
    s.mean_val = (float)(sum / size);
    return s;
}

static void print_stats(const char* name, const BufferStats& s) {
    printf("  %-20s | min=%8.4f  max=%8.4f  mean=%8.5f  nonzero=%d/%d\n",
           name, s.min_val, s.max_val, s.mean_val, s.nonzero, s.total);
}

static bool compare_outputs(const data_t* hls_out, const data_t* cpu_out,
                            int size, float tol, const char* layer_name)
{
    int mismatches = 0; float max_diff = 0.0f;
    for (int i = 0; i < size; i++) {
        float diff = fabs((float)hls_out[i] - (float)cpu_out[i]);
        if (diff > max_diff) max_diff = diff;
        if (diff > tol) mismatches++;
    }
    if (mismatches > 0) {
        printf("  %s MISMATCH: %d/%d elements differ > %.4f (max_diff=%.6f)\n",
               layer_name, mismatches, size, tol, max_diff);
        return false;
    }
    printf("  %s MATCH: max_diff=%.6f (tol=%.4f)\n", layer_name, max_diff, tol);
    return true;
}

int main() {
    printf("============================================================\n");
    printf("  CNN Accelerator v2 -- C-Simulation Testbench\n");
    printf("  data_t/weight_t: AP_RND_CONV+AP_SAT   accum_t<36,22>   prod_t<32,12>\n");
    printf("  Target: Kria K26 SOM -- v2 IMPLEMENTED, NEVER PROGRAMMED ON HARDWARE\n");
    printf("  NOT RUN -- vitis_hls unavailable, see file header\n");
    printf("============================================================\n\n");

    const int INPUT_SIZE = 160 * 160 * 3;
    const int CONV1_SIZE = 160 * 160 * 16;
    const int POOL1_SIZE = 80  * 80  * 16;
    const int CONV2_SIZE = 80  * 80  * 32;
    const int POOL2_SIZE = 40  * 40  * 32;
    const int CONV3_SIZE = 40  * 40  * 64;
    const int CONV4_SIZE = 40  * 40  * 128;
    const int POOL3_SIZE = 20  * 20  * 128;
    const int DET_CH     = 45;
    const int DET_SIZE   = 20 * 20 * DET_CH;

    data_t* input     = new data_t[INPUT_SIZE];
    data_t* conv1_out = new data_t[CONV1_SIZE];
    data_t* pool1_out = new data_t[POOL1_SIZE];
    data_t* conv2_out = new data_t[CONV2_SIZE];
    data_t* pool2_out = new data_t[POOL2_SIZE];
    data_t* conv3_out = new data_t[CONV3_SIZE];
    data_t* conv4_out = new data_t[CONV4_SIZE];
    data_t* pool3_out = new data_t[POOL3_SIZE];
    data_t* det_out   = new data_t[DET_SIZE];

    data_t* cpu_conv1 = new data_t[CONV1_SIZE];
    data_t* cpu_pool1 = new data_t[POOL1_SIZE];
    data_t* cpu_conv2 = new data_t[CONV2_SIZE];

    printf("[1/7] Loading weights from evidence/orphan/weights/ (.npy) ...\n");

    const int W1_SIZE = 3*3*3*16,   B1_SIZE = 16;
    const int W2_SIZE = 3*3*16*32,  B2_SIZE = 32;
    const int W3_SIZE = 3*3*32*64,  B3_SIZE = 64;
    const int W4_SIZE = 3*3*64*128, B4_SIZE = 128;
    const int W5_SIZE = 1*1*128*DET_CH, B5_SIZE = DET_CH;

    float* w1_f = new float[W1_SIZE]; float* b1_f = new float[B1_SIZE];
    float* w2_f = new float[W2_SIZE]; float* b2_f = new float[B2_SIZE];
    float* w3_f = new float[W3_SIZE]; float* b3_f = new float[B3_SIZE];
    float* w4_f = new float[W4_SIZE]; float* b4_f = new float[B4_SIZE];
    float* w5_f = new float[W5_SIZE]; float* b5_f = new float[B5_SIZE];

    bool ok = true;
    ok &= load_npy_f32("evidence/orphan/weights/Conv1_w.npy", w1_f, W1_SIZE);
    ok &= load_npy_f32("evidence/orphan/weights/Conv1_b.npy", b1_f, B1_SIZE);
    ok &= load_npy_f32("evidence/orphan/weights/Conv2_w.npy", w2_f, W2_SIZE);
    ok &= load_npy_f32("evidence/orphan/weights/Conv2_b.npy", b2_f, B2_SIZE);
    ok &= load_npy_f32("evidence/orphan/weights/Conv3_w.npy", w3_f, W3_SIZE);
    ok &= load_npy_f32("evidence/orphan/weights/Conv3_b.npy", b3_f, B3_SIZE);
    ok &= load_npy_f32("evidence/orphan/weights/Conv4_w.npy", w4_f, W4_SIZE);
    ok &= load_npy_f32("evidence/orphan/weights/Conv4_b.npy", b4_f, B4_SIZE);
    ok &= load_npy_f32("evidence/orphan/weights/DetHead_w.npy", w5_f, W5_SIZE);
    ok &= load_npy_f32("evidence/orphan/weights/DetHead_b.npy", b5_f, B5_SIZE);
    if (!ok) { printf("ERROR: weight load failed\n"); return 1; }

    weight_t* w1_nchw = new weight_t[W1_SIZE]; weight_t* b1 = new weight_t[B1_SIZE];
    weight_t* w2_nchw = new weight_t[W2_SIZE]; weight_t* b2 = new weight_t[B2_SIZE];
    weight_t* w3_nchw = new weight_t[W3_SIZE]; weight_t* b3 = new weight_t[B3_SIZE];
    weight_t* w4_nchw = new weight_t[W4_SIZE]; weight_t* b4 = new weight_t[B4_SIZE];
    weight_t* w5_nchw = new weight_t[W5_SIZE]; weight_t* b5 = new weight_t[B5_SIZE];

    for (int i = 0; i < W1_SIZE; i++) w1_nchw[i] = weight_t(w1_f[i]);
    for (int i = 0; i < B1_SIZE; i++) b1[i]      = weight_t(b1_f[i]);
    for (int i = 0; i < W2_SIZE; i++) w2_nchw[i] = weight_t(w2_f[i]);
    for (int i = 0; i < B2_SIZE; i++) b2[i]      = weight_t(b2_f[i]);
    for (int i = 0; i < W3_SIZE; i++) w3_nchw[i] = weight_t(w3_f[i]);
    for (int i = 0; i < B3_SIZE; i++) b3[i]      = weight_t(b3_f[i]);
    for (int i = 0; i < W4_SIZE; i++) w4_nchw[i] = weight_t(w4_f[i]);
    for (int i = 0; i < B4_SIZE; i++) b4[i]      = weight_t(b4_f[i]);
    for (int i = 0; i < W5_SIZE; i++) w5_nchw[i] = weight_t(w5_f[i]);
    for (int i = 0; i < B5_SIZE; i++) b5[i]      = weight_t(b5_f[i]);

    printf("[2/7] Creating test input (160x160x3 ramp) ...\n\n");
    for (int i = 0; i < INPUT_SIZE; i++)
        input[i] = data_t((float)(i % 256) / 255.0f);

    printf("[3/7] Running HLS accelerator pipeline (8 IP calls) ...\n\n");

    printf("  Layer 1: Conv2D 160x160x3 -> 160x160x16 (3x3, relu)\n");
    cnn_accel_top(input, conv1_out, w1_nchw, b1, 160, 160, 3, 16, MODE_CONV_RELU, 3);
    print_stats("conv1_out", compute_stats(conv1_out, CONV1_SIZE));

    printf("  Layer 2: MaxPool 160x160x16 -> 80x80x16\n");
    cnn_accel_top(conv1_out, pool1_out, w1_nchw, b1, 160, 160, 16, 16, MODE_MAXPOOL, 3);
    print_stats("pool1_out", compute_stats(pool1_out, POOL1_SIZE));

    printf("  Layer 3: Conv2D 80x80x16 -> 80x80x32 (3x3, relu)\n");
    cnn_accel_top(pool1_out, conv2_out, w2_nchw, b2, 80, 80, 16, 32, MODE_CONV_RELU, 3);
    print_stats("conv2_out", compute_stats(conv2_out, CONV2_SIZE));

    printf("  Layer 4: MaxPool 80x80x32 -> 40x40x32\n");
    cnn_accel_top(conv2_out, pool2_out, w2_nchw, b2, 80, 80, 32, 32, MODE_MAXPOOL, 3);
    print_stats("pool2_out", compute_stats(pool2_out, POOL2_SIZE));

    printf("  Layer 5: Conv2D 40x40x32 -> 40x40x64 (3x3, relu)\n");
    cnn_accel_top(pool2_out, conv3_out, w3_nchw, b3, 40, 40, 32, 64, MODE_CONV_RELU, 3);
    print_stats("conv3_out", compute_stats(conv3_out, CONV3_SIZE));

    printf("  Layer 6: Conv2D 40x40x64 -> 40x40x128 (3x3, relu)\n");
    cnn_accel_top(conv3_out, conv4_out, w4_nchw, b4, 40, 40, 64, 128, MODE_CONV_RELU, 3);
    print_stats("conv4_out", compute_stats(conv4_out, CONV4_SIZE));

    printf("  Layer 7: MaxPool 40x40x128 -> 20x20x128\n");
    cnn_accel_top(conv4_out, pool3_out, w4_nchw, b4, 40, 40, 128, 128, MODE_MAXPOOL, 3);
    print_stats("pool3_out", compute_stats(pool3_out, POOL3_SIZE));

    printf("  Layer 8: Conv1x1 20x20x128 -> 20x20x45 (linear, DEPLOYED DetHead)\n");
    printf("           [P0-B] no manual clamp on this layer -- AP_SAT on data_t only\n");
    cnn_accel_top(pool3_out, det_out, w5_nchw, b5, 20, 20, 128, DET_CH, MODE_CONV_LINEAR, 1);
    print_stats("det_out", compute_stats(det_out, DET_SIZE));

    printf("\n[4/7] Running CPU baseline (ReLU layers 1-3 ONLY -- see file header"
           " for why DetHead is excluded from this comparison) ...\n\n");
    cpu_conv2d_relu_v2(input, cpu_conv1, w1_nchw, b1, 160, 160, 3, 16, 3);
    cpu_maxpool(cpu_conv1, cpu_pool1, 160, 160, 16);
    cpu_conv2d_relu_v2(cpu_pool1, cpu_conv2, w2_nchw, b2, 80, 80, 16, 32, 3);

    printf("[5/7] HLS vs CPU verification (float-rounding CPU model -- NOT bit-\n");
    printf("      exact vs AP_RND_CONV; tolerance is loose by design, see header) ...\n\n");
    float tol = 0.05f;
    bool match = true;
    match &= compare_outputs(conv1_out, cpu_conv1, CONV1_SIZE, tol, "Conv1");
    match &= compare_outputs(pool1_out, cpu_pool1, POOL1_SIZE, tol, "Pool1");
    match &= compare_outputs(conv2_out, cpu_conv2, CONV2_SIZE, tol, "Conv2");

    printf("\n[6/7] Sanity checks ...\n");
    bool pass = true;
    BufferStats pool3_stats = compute_stats(pool3_out, POOL3_SIZE);
    if (pool3_stats.nonzero == 0) { printf("  FAIL: backbone all zero\n"); pass = false; }
    if (pool3_stats.min_val < 0.0f) { printf("  FAIL: backbone ReLU violation\n"); pass = false; }
    if (!match) { printf("  FAIL: HLS != CPU reference\n"); pass = false; }

    BufferStats det_stats = compute_stats(det_out, DET_SIZE);
    if (det_stats.nonzero == 0) { printf("  FAIL: DetHead output all zero\n"); pass = false; }
    else printf("  DetHead: %d/%d nonzero (OK)\n", det_stats.nonzero, det_stats.total);

    printf("\n[7/7] Test result: %s (NOT RUN -- no vitis_hls in this environment)\n",
           pass ? "WOULD PASS (static check only)" : "WOULD FAIL");
    printf("============================================================\n\n");

    delete[] input; delete[] conv1_out; delete[] pool1_out;
    delete[] conv2_out; delete[] pool2_out; delete[] conv3_out;
    delete[] conv4_out; delete[] pool3_out; delete[] det_out;
    delete[] cpu_conv1; delete[] cpu_pool1; delete[] cpu_conv2;
    delete[] w1_nchw; delete[] w2_nchw; delete[] w3_nchw; delete[] w4_nchw; delete[] w5_nchw;
    delete[] b1; delete[] b2; delete[] b3; delete[] b4; delete[] b5;
    delete[] w1_f; delete[] w2_f; delete[] w3_f; delete[] w4_f; delete[] w5_f;
    delete[] b1_f; delete[] b2_f; delete[] b3_f; delete[] b4_f; delete[] b5_f;

    return pass ? 0 : 1;
}
