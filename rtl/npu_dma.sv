// DMA front-end for npu_avmm: same Avalon-MM slave window as the plain NPU, plus an Avalon-MM
// master that moves a 2-D block between system RAM and the NPU buffers. The NPU core
// (npu_avmm.sv) is instantiated unchanged.
//
// Extra write-only registers (byte offsets inside the NPU window):
//   0x0080 DMA_RAM    RAM byte address of the first word (4-byte aligned)
//   0x0084 DMA_STRIDE bytes from one row to the next in RAM (4-byte aligned)
//   0x0088 DMA_NPU    byte offset inside the NPU window (0x4000 WEIGHT, 0x8000 ABUF, 0x1000 QBUF,
//                     0x2000 FMAP, the 2 KiB feature-map buffer of npu_conv.sv, reachable by DMA only)
//   0x008C DMA_SIZE   [15:0] rows, [23:16] words per row
//   0x0090 DMA_CTRL   bit0 start, bit1 direction (0: RAM -> NPU, 1: NPU -> RAM)
//   0x00C0..0x00FF    im2col and max-pooling, see npu_conv.sv
// The NPU side of a transfer is contiguous; only the RAM side has a stride.
//
// No polling and no status register: while a transfer, im2col or
// pooling runs every slave access is held with
// waitrequest, so the next CPU access to the NPU window returns only after it finished.
module npu_dma_avmm #(
    parameter N     = 4,
    parameter DEPTH = 64
) (
    input  logic        clk,
    input  logic        reset_n,
    // CPU side (word addressed, as npu_avmm)
    input  logic [13:0] avs_address,
    input  logic        avs_read,
    input  logic        avs_write,
    input  logic [31:0] avs_writedata,
    output logic [31:0] avs_readdata,
    output logic        avs_readdatavalid,
    output logic        avs_waitrequest,
    // memory side (byte addressed)
    output logic [31:0] avm_address,
    output logic        avm_read,
    output logic        avm_write,
    output logic [31:0] avm_writedata,
    input  logic [31:0] avm_readdata,
    input  logic        avm_readdatavalid,
    input  logic        avm_waitrequest
);
    typedef enum logic [2:0] {S_IDLE, S_LOAD, S_QREAD, S_QWAIT, S_STORE} state_t;
    state_t st;

    logic cv_busy;
    wire  dma_busy = st != S_IDLE;
    wire  busy     = dma_busy || cv_busy;     // never both: a start needs busy = 0

    logic [31:0] r_ram, r_stride;
    logic [13:0] r_npu;               // NPU word address
    logic [15:0] r_rows;
    logic [7:0]  r_words;

    logic [31:0] row_base;            // RAM address of the current row
    logic [15:0] row;
    logic [7:0]  word;
    logic        issued_all;
    logic [23:0] total, done_cnt;     // words of the block / words written into the NPU
    logic [13:0] npu_addr;
    logic [31:0] q_data;

    logic [31:0] core_rdata;
    logic        core_rdv, core_wait;
    logic        cpu_rd_q;            // the pending core read belongs to the CPU

    logic        cv_we, cv_re;
    logic [13:0] cv_addr;
    logic [31:0] cv_wdata, fm_rdata;
    logic        fm_rdv;

    wire cpu_wr = avs_write && !busy;
    wire cpu_rd = avs_read  && !busy;
    wire dma_reg_wr = cpu_wr && avs_address[13:4] == 10'h002;   // bytes 0x80..0xBF
    wire cv_reg_wr  = cpu_wr && avs_address[13:4] == 10'h003;   // bytes 0xC0..0xFF

    // DMA accesses on the NPU side go to the core or, at 0x2000, to FMAP
    wire to_fmap  = npu_addr[13:10] == 4'b0010;
    wire dma_we   = st == S_LOAD && avm_readdatavalid;
    wire dma_re   = st == S_QREAD;

    wire last_word = word + 8'd1 == r_words;
    wire last_row  = row + 16'd1 == r_rows;

    assign avs_waitrequest   = busy;
    assign avs_readdata      = core_rdata;
    assign avs_readdatavalid = core_rdv && cpu_rd_q;

    assign avm_address   = row_base + {22'd0, word, 2'b00};
    assign avm_read      = st == S_LOAD && !issued_all;
    assign avm_write     = st == S_STORE;
    assign avm_writedata = q_data;

    npu_avmm #(.N(N), .DEPTH(DEPTH)) u_npu (
        .clk, .reset_n,
        .avs_address       (cv_busy ? cv_addr  : dma_busy ? npu_addr : avs_address),
        .avs_read          (cv_busy ? cv_re    : dma_busy ? dma_re && !to_fmap : cpu_rd),
        .avs_write         (cv_busy ? cv_we    : dma_busy ? dma_we && !to_fmap
                                               : cpu_wr && !dma_reg_wr && !cv_reg_wr),
        .avs_writedata     (cv_busy ? cv_wdata : dma_busy ? avm_readdata : avs_writedata),
        .avs_readdata      (core_rdata),
        .avs_readdatavalid (core_rdv),
        .avs_waitrequest   (core_wait)     // always 0 in npu_avmm
    );

    npu_conv #(.N(N)) u_conv (
        .clk, .reset_n,
        .reg_we(cv_reg_wr), .reg_addr(avs_address[3:0]), .reg_wdata(avs_writedata),
        .busy(cv_busy),
        .fm_we(dma_we && to_fmap), .fm_re(dma_re && to_fmap), .fm_addr(npu_addr[8:0]),
        .fm_wdata(avm_readdata), .fm_rdata,
        .core_we(cv_we), .core_re(cv_re), .core_addr(cv_addr), .core_wdata(cv_wdata),
        .core_rdata, .core_rdv
    );

    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) begin
            st <= S_IDLE; cpu_rd_q <= 1'b0; fm_rdv <= 1'b0;
            r_ram <= '0; r_stride <= '0; r_npu <= '0; r_rows <= '0; r_words <= '0;
            row_base <= '0; row <= '0; word <= '0; issued_all <= 1'b0;
            total <= '0; done_cnt <= '0; npu_addr <= '0; q_data <= '0;
        end else begin
            cpu_rd_q <= cpu_rd;
            fm_rdv   <= dma_re && to_fmap;

            if (dma_reg_wr) begin
                case (avs_address[3:0])
                    4'd0: r_ram    <= avs_writedata;
                    4'd1: r_stride <= avs_writedata;
                    4'd2: r_npu    <= avs_writedata[15:2];
                    4'd3: begin r_rows <= avs_writedata[15:0]; r_words <= avs_writedata[23:16]; end
                    4'd4: if (avs_writedata[0] && r_rows != 0 && r_words != 0) begin
                        row_base <= r_ram; row <= '0; word <= '0; issued_all <= 1'b0;
                        total <= r_rows * r_words; done_cnt <= '0; npu_addr <= r_npu;
                        st <= avs_writedata[1] ? S_QREAD : S_LOAD;
                    end
                    default: ;
                endcase
            end

            // advance the RAM address: a read was accepted (load) or a write was accepted (store)
            if ((avm_read || avm_write) && !avm_waitrequest) begin
                if (!last_word) word <= word + 8'd1;
                else begin
                    word <= '0;
                    row_base <= row_base + r_stride;
                    if (last_row) issued_all <= 1'b1;
                    else row <= row + 16'd1;
                end
            end

            case (st)
                // pipelined reads; returned words are written to consecutive NPU addresses
                S_LOAD: if (avm_readdatavalid) begin
                    npu_addr <= npu_addr + 14'd1;
                    done_cnt <= done_cnt + 24'd1;
                    if (done_cnt + 24'd1 == total) st <= S_IDLE;
                end
                S_QREAD: st <= S_QWAIT;
                S_QWAIT: if (core_rdv || fm_rdv) begin q_data <= fm_rdv ? fm_rdata : core_rdata; st <= S_STORE; end
                S_STORE: if (!avm_waitrequest) begin
                    npu_addr <= npu_addr + 14'd1;
                    st <= (last_word && last_row) ? S_IDLE : S_QREAD;
                end
                default: ;
            endcase
        end
    end
endmodule
