// Convolution helper used by npu_dma_avmm: 2 KiB feature-map buffer (FMAP), im2col address
// generator (FMAP -> ABUF) and 2x2 stride-2 max-pooling (QBUF -> FMAP).
// Feature maps are stored [channel][y][x], one int8 per element, at any byte address in FMAP.
// Only additions are needed here: the firmware precomputes the address steps.
//
// Write-only registers (byte offsets inside the NPU window):
//   0x00C0 IM_BASE   FMAP address of the top-left pixel of the first patch
//   0x00C4 IM_POS    [7:0] output width OW, [15:8] x of the first patch, [23:16] step at the end
//                    of an output row (= W - OW + 1)
//   0x00C8 IM_KOFF   offset of the first patch element inside the patch
//   0x00CC IM_KPOS   [3:0] kernel size, [7:4] first kx, [11:8] first ky, [20:16] valid elements
//                    (the remaining elements of the ABUF row are written as 0)
//   0x00D0 IM_KSTEP  [11:0] step to the next kernel row, [27:16] step to the next channel
//   0x00D4 IM_ROWS   number of patches; the write starts im2col into ABUF rows 0..rows-1
//   0x00D8 PL_DST    FMAP address of the pooled element for QBUF row 0, column 0
//   0x00DC PL_POS    [7:0] input width OW (even), [15:8] x of row 0, [16] y of row 0 is odd,
//                    [28:24] valid channels (columns of QBUF)
//   0x00E0 PL_PLANE  FMAP distance between two output channels
//   0x00E4 PL_ROWS   number of QBUF rows; the write starts pooling
// Rows arrive in raster order, so the (even y, even x) element of each window comes first and
// initialises the output; the other three are max-merged. Windows may straddle two QBUF tiles.
module npu_conv #(
    parameter N = 4
) (
    input  logic        clk,
    input  logic        reset_n,
    input  logic        reg_we,
    input  logic [3:0]  reg_addr,
    input  logic [31:0] reg_wdata,
    output logic        busy,
    // FMAP word port of the DMA (used only while busy = 0)
    input  logic        fm_we,
    input  logic        fm_re,
    input  logic [8:0]  fm_addr,
    input  logic [31:0] fm_wdata,
    output logic [31:0] fm_rdata,      // one cycle after fm_re
    // port of the NPU core (word addresses, read latency 1)
    output logic        core_we,
    output logic        core_re,
    output logic [13:0] core_addr,
    output logic [31:0] core_wdata,
    input  logic [31:0] core_rdata,
    input  logic        core_rdv
);
    localparam WPR = N / 4;

    typedef enum logic [2:0] {S_IDLE, S_IM, S_IMEND, P_REQ, P_WAIT, P_RD, P_WR} state_t;
    state_t st;
    assign busy = st != S_IDLE;

    // ---------------- registers ----------------
    logic [10:0] im_base, im_koff, im_kstep, im_cstep;
    logic [7:0]  im_ow, im_x0, im_rstep;
    logic [3:0]  im_k, im_kx0, im_ky0;
    logic [4:0]  im_nv;
    logic [10:0] pl_dst, pl_plane;
    logic [7:0]  pl_ow, pl_x0;
    logic        pl_odd0;
    logic [4:0]  pl_nch;

    // ---------------- FMAP ----------------
    (* ramstyle = "M10K, no_rw_check" *) logic [3:0][7:0] mem [512];
    logic        m_re;
    logic [3:0]  m_be;
    logic [8:0]  m_raddr, m_waddr;
    logic [31:0] m_wdata, m_rdata;
    always_ff @(posedge clk) begin
        if (m_be[0]) mem[m_waddr][0] <= m_wdata[7:0];
        if (m_be[1]) mem[m_waddr][1] <= m_wdata[15:8];
        if (m_be[2]) mem[m_waddr][2] <= m_wdata[23:16];
        if (m_be[3]) mem[m_waddr][3] <= m_wdata[31:24];
        if (m_re) m_rdata <= mem[m_raddr];
    end
    assign fm_rdata = m_rdata;

    // ---------------- shared counters ----------------
    logic [15:0] rows, row;
    logic [10:0] pos;                 // FMAP address of the current patch / pooled element
    logic [7:0]  x;
    wire last_row = row + 16'd1 == rows;

    // ---------------- im2col: one element per clock ----------------
    logic [10:0] koff;
    logic [3:0]  kx, ky;
    logic [4:0]  lane;                // element index in the ABUF row, 0..N-1
    wire         lane_ok   = lane < im_nv;
    wire         last_lane = lane == 5'(N - 1);
    wire         last_kx   = kx + 4'd1 == im_k;
    wire         last_ky   = ky + 4'd1 == im_k;
    wire [10:0]  im_addr   = pos + koff;
    // stage 1: byte returned by FMAP, packed into words
    logic        s1_v, s1_ok, s1_end;
    logic [1:0]  s1_sel, s1_lane;
    logic [23:0] pack;
    logic [11:0] aw;                  // ABUF word index (contiguous)
    wire [7:0]   s1_byte = s1_ok ? m_rdata[8*s1_sel +: 8] : 8'd0;

    // ---------------- pooling ----------------
    logic        odd_y;
    logic [10:0] cpos;                // pos + channel * plane
    logic [4:0]  ch;
    logic [11:0] qw;                  // QBUF word index of the current word
    logic [11:0] qrow;                // QBUF word index of the current row
    logic [31:0] q;
    wire signed [7:0] q_byte = q[8*ch[1:0] +: 8];
    wire signed [7:0] m_byte = m_rdata[8*cpos[1:0] +: 8];
    wire         first   = !odd_y && !x[0];
    wire [7:0]   pl_byte = (first || q_byte > m_byte) ? q_byte : m_byte;
    wire         last_ch = ch + 5'd1 == pl_nch;

    always_comb begin
        m_re    = fm_re;
        m_raddr = fm_addr;
        if (st == S_IM)      begin m_re = 1'b1; m_raddr = im_addr[10:2]; end
        else if (st == P_RD) begin m_re = 1'b1; m_raddr = cpos[10:2]; end
        m_be    = {4{fm_we}};
        m_waddr = fm_addr;
        m_wdata = fm_wdata;
        if (st == P_WR) begin
            m_be    = 4'b0001 << cpos[1:0];
            m_waddr = cpos[10:2];
            m_wdata = {4{pl_byte}};
        end
        core_re    = st == P_REQ;
        core_we    = s1_v && s1_lane == 2'd3;
        core_wdata = {s1_byte, pack};
        core_addr  = core_re ? {2'b00, 2'b01, qw[9:0]} : {2'b10, aw};   // QBUF 0x1000, ABUF 0x8000
    end

    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) begin
            st <= S_IDLE;
            im_base <= '0; im_koff <= '0; im_kstep <= '0; im_cstep <= '0;
            im_ow <= '0; im_x0 <= '0; im_rstep <= '0; im_k <= '0; im_kx0 <= '0; im_ky0 <= '0; im_nv <= '0;
            pl_dst <= '0; pl_plane <= '0; pl_ow <= '0; pl_x0 <= '0; pl_odd0 <= 1'b0; pl_nch <= '0;
            rows <= '0; row <= '0; pos <= '0; x <= '0;
            koff <= '0; kx <= '0; ky <= '0; lane <= '0;
            s1_v <= 1'b0; s1_ok <= 1'b0; s1_end <= 1'b0; s1_sel <= '0; s1_lane <= '0; pack <= '0; aw <= '0;
            odd_y <= 1'b0; cpos <= '0; ch <= '0; qw <= '0; qrow <= '0; q <= '0;
        end else begin
            if (reg_we && !busy) begin
                case (reg_addr)
                    4'd0: im_base <= reg_wdata[10:0];
                    4'd1: begin im_ow <= reg_wdata[7:0]; im_x0 <= reg_wdata[15:8]; im_rstep <= reg_wdata[23:16]; end
                    4'd2: im_koff <= reg_wdata[10:0];
                    4'd3: begin
                        im_k <= reg_wdata[3:0]; im_kx0 <= reg_wdata[7:4]; im_ky0 <= reg_wdata[11:8];
                        im_nv <= reg_wdata[20:16];
                    end
                    4'd4: begin im_kstep <= reg_wdata[10:0]; im_cstep <= reg_wdata[26:16]; end
                    4'd5: if (reg_wdata[15:0] != 0) begin
                        st <= S_IM; rows <= reg_wdata[15:0]; row <= '0;
                        pos <= im_base; x <= im_x0;
                        koff <= im_koff; kx <= im_kx0; ky <= im_ky0; lane <= '0; aw <= '0;
                    end
                    4'd6: pl_dst <= reg_wdata[10:0];
                    4'd7: begin
                        pl_ow <= reg_wdata[7:0]; pl_x0 <= reg_wdata[15:8]; pl_odd0 <= reg_wdata[16];
                        pl_nch <= reg_wdata[28:24];
                    end
                    4'd8: pl_plane <= reg_wdata[10:0];
                    4'd9: if (reg_wdata[15:0] != 0 && pl_nch != 0) begin
                        st <= P_REQ; rows <= reg_wdata[15:0]; row <= '0;
                        pos <= pl_dst; cpos <= pl_dst; x <= pl_x0; odd_y <= pl_odd0;
                        ch <= '0; qw <= '0; qrow <= '0;
                    end
                    default: ;
                endcase
            end

            // im2col stage 1: collect four bytes, write the ABUF word with the fourth one
            s1_v    <= st == S_IM;
            s1_ok   <= lane_ok;
            s1_sel  <= im_addr[1:0];
            s1_lane <= lane[1:0];
            s1_end  <= last_lane && last_row;
            if (s1_v) begin
                pack <= {s1_byte, pack[23:8]};
                if (s1_lane == 2'd3) aw <= aw + 12'd1;
            end

            case (st)
                S_IM: begin
                    if (last_lane) begin
                        lane <= '0; koff <= im_koff; kx <= im_kx0; ky <= im_ky0;
                        row <= row + 16'd1;
                        if (x + 8'd1 == im_ow) begin x <= '0; pos <= pos + 11'(im_rstep); end
                        else begin x <= x + 8'd1; pos <= pos + 11'd1; end
                        if (last_row) st <= S_IMEND;
                    end else begin
                        lane <= lane + 5'd1;
                        if (!last_kx) begin kx <= kx + 4'd1; koff <= koff + 11'd1; end
                        else begin
                            kx <= '0;
                            if (!last_ky) begin ky <= ky + 4'd1; koff <= koff + im_kstep; end
                            else begin ky <= '0; koff <= koff + im_cstep; end
                        end
                    end
                end
                S_IMEND: if (s1_v && s1_end) st <= S_IDLE;      // last word is written in this cycle

                P_REQ:  st <= P_WAIT;
                P_WAIT: if (core_rdv) begin q <= core_rdata; st <= P_RD; end
                P_RD:   st <= P_WR;
                P_WR: begin
                    if (!last_ch) begin
                        ch <= ch + 5'd1; cpos <= cpos + pl_plane;
                        if (ch[1:0] == 2'd3) begin qw <= qw + 12'd1; st <= P_REQ; end
                        else st <= P_RD;
                    end else begin
                        ch <= '0; row <= row + 16'd1;
                        qw <= qrow + 12'(WPR); qrow <= qrow + 12'(WPR);
                        // next input element: same output for x even -> odd
                        if (x + 8'd1 == pl_ow) begin
                            x <= '0; odd_y <= !odd_y;
                            if (odd_y) begin pos <= pos + 11'd1; cpos <= pos + 11'd1; end
                            else begin
                                pos  <= pos - 11'(pl_ow[7:1]) + 11'd1;
                                cpos <= pos - 11'(pl_ow[7:1]) + 11'd1;
                            end
                        end else begin
                            x <= x + 8'd1;
                            pos  <= pos + 11'(x[0]);
                            cpos <= pos + 11'(x[0]);
                        end
                        st <= last_row ? S_IDLE : P_REQ;
                    end
                end
                default: ;
            endcase
        end
    end
endmodule
