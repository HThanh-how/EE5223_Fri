// LCD 2004 (HD44780, 4-bit, RW=GND) driven by a 6-bit output PIO (lcd_pio at LCD_BASE).
// Included by platform.c only. Everything that goes to the JTAG UART through putc_()
// is ALSO mirrored here (platform.h calls lcd_putc), so the terminal output is unchanged.
//
// PIO bit  : 5    4    3   2   1   0          (de10_nano_top.sv: LCD[5:0])
// LCD pin  : RS   EN   D7  D6  D5  D4
// JP7 pin  : 28   26   14  16  18  20
// FPGA pin : AF21 AE22 AH26 AF25 AF23 AH22
//
// Screen layout (20x4):
//   row 0 : "NPU <PROGRAM>"  + status right-aligned (RUN / PASS / FAIL / TRAP)
//   row 1-3: the last three lines the firmware printed, compacted to 20 chars
//            (a trailing PASS/FAIL is kept right-aligned, so it is never cut off)
#ifndef LCD_H
#define LCD_H

#define LCD_COLS 20
#define LCD_ROWS 4
#define LCD_RS   0x20u
#define LCD_EN   0x10u

#ifndef PROG_NAME
#define PROG_NAME "fw"
#endif

// Busy-wait that is >= the requested time on every core (a volatile loop iteration is at
// least 4 cycles even on Nios V/g; 13 iterations/us * 4 cycles >= 50 cycles = 1 us at 50 MHz).
// Slower cores (PicoRV32, ~20 cycles/iteration) simply wait longer, which is harmless.
static void lcd_delay_us(uint32_t us) {
    volatile uint32_t n = us * 13u;
    while (n) n--;
}

// One 4-bit transfer: set up RS + data, pulse EN (>= 450 ns high).
static void lcd_nib(uint32_t rs, uint32_t nib) {
    uint32_t v = (rs ? LCD_RS : 0u) | (nib & 15u);
    MMIO32(LCD_BASE) = v;
    lcd_delay_us(1);
    MMIO32(LCD_BASE) = v | LCD_EN;
    lcd_delay_us(1);
    MMIO32(LCD_BASE) = v;
    lcd_delay_us(1);
}
static void lcd_byte(uint32_t rs, uint32_t b) {
    lcd_nib(rs, b >> 4);
    lcd_nib(rs, b);
    lcd_delay_us(50);                       // every command/data write needs < 40 us
}
static void lcd_cmd(uint32_t c) { lcd_byte(0, c); }

static const uint8_t lcd_row_addr[LCD_ROWS] = { 0x00, 0x40, 0x14, 0x54 };   // 2004 DDRAM map

// shadow copy of what is on the glass: only rows that changed are rewritten
static char lcd_shadow[LCD_ROWS][LCD_COLS + 1];

static void lcd_row_write(int r, const char *s) {       // s is padded/cut to LCD_COLS
    char t[LCD_COLS + 1];
    int i = 0;
    while (i < LCD_COLS && s[i]) { t[i] = s[i]; i++; }
    while (i < LCD_COLS) t[i++] = ' ';
    t[LCD_COLS] = 0;
    for (i = 0; i < LCD_COLS; i++) if (t[i] != lcd_shadow[r][i]) break;
    if (i == LCD_COLS) return;
    lcd_cmd(0x80 | lcd_row_addr[r]);
    for (i = 0; i < LCD_COLS; i++) { lcd_byte(1, (uint8_t)t[i]); lcd_shadow[r][i] = t[i]; }
}

static void lcd_hw_init(void) {
    MMIO32(LCD_BASE) = 0;
    lcd_delay_us(50000);                    // > 40 ms after power-up
    lcd_nib(0, 0x3); lcd_delay_us(5000);    // reset-by-instruction sequence
    lcd_nib(0, 0x3); lcd_delay_us(200);
    lcd_nib(0, 0x3); lcd_delay_us(200);
    lcd_nib(0, 0x2); lcd_delay_us(200);     // switch to 4-bit mode
    lcd_cmd(0x28);                          // 4-bit, 2 lines (= 4 rows on a 2004), 5x8 font
    lcd_cmd(0x08);                          // display off
    lcd_cmd(0x01); lcd_delay_us(3000);      // clear (1.5 ms)
    lcd_cmd(0x06);                          // entry mode: increment, no shift
    lcd_cmd(0x0C);                          // display on, cursor off, blink off
    for (int r = 0; r < LCD_ROWS; r++) lcd_shadow[r][0] = 0;
    for (int r = 0; r < LCD_ROWS; r++) for (int c = 0; c < LCD_COLS; c++) lcd_shadow[r][c] = ' ';
}

// ---- title row ----
static void lcd_title(const char *status) {            // status: exactly 4 chars
    char t[LCD_COLS + 1];
    const char *p = PROG_NAME;
    int i = 0;
    t[i++] = 'N'; t[i++] = 'P'; t[i++] = 'U'; t[i++] = ' ';
    while (*p && i < LCD_COLS - 5) { t[i++] = (*p >= 'a' && *p <= 'z') ? (char)(*p - 32) : *p; p++; }
    while (i < LCD_COLS - 4) t[i++] = ' ';
    for (int k = 0; k < 4; k++) t[i++] = status[k];
    t[i] = 0;
    lcd_row_write(0, t);
}

// ---- history rows ----
static char lcd_hist[3][LCD_COLS + 1];

static int lcd_starts(const char *s, const char *p) {
    while (*p) { if (*s++ != *p++) return 0; }
    return 1;
}

// ---- special formatters for the known cnn / lstm result lines ----
// find "key=" in s and parse the unsigned number after it
static int lcd_num(const char *s, const char *key, uint32_t *v) {
    for (; *s; s++) {
        if (lcd_starts(s, key)) {
            const char *p = s;
            while (*key++) p++;
            if (*p < '0' || *p > '9') return 0;
            uint32_t x = 0;
            while (*p >= '0' && *p <= '9') x = x * 10 + (uint32_t)(*p++ - '0');
            *v = x;
            return 1;
        }
    }
    return 0;
}
static char *lcd_cat(char *o, const char *t) { while (*t) *o++ = *t++; return o; }
static char *lcd_dec(char *o, uint32_t v) {
    char b[11]; int i = 0;
    if (!v) { *o++ = '0'; return o; }
    while (v) { b[i++] = (char)('0' + v % 10); v /= 10; }
    while (i) *o++ = b[--i];
    return o;
}
static char *lcd_x100(char *o, uint32_t v) {          // v/100 with two decimals: 326 -> 3.26
    o = lcd_dec(o, v / 100); *o++ = '.';
    *o++ = (char)('0' + (v / 10) % 10); *o++ = (char)('0' + v % 10);
    return o;
}

// returns 1 if `in` is one of the known result lines and `out` was filled (NUL-terminated, <= 20 chars)
static int lcd_special(const char *in, char *out) {
    uint32_t a, b, c, d;
    char *o = out;
    if (lcd_starts(in, "img ")) {                      // img 3 label=1 pred=1 cpu_cyc=.. npu_cyc=..
        const char *p = in + 4;
        a = 0;
        while (*p >= '0' && *p <= '9') a = a * 10 + (uint32_t)(*p++ - '0');
        if (lcd_num(in, "label=", &b) && lcd_num(in, "pred=", &c) &&
            lcd_num(in, "cpu_cyc=", &d)) {
            uint32_t npu;
            if (!lcd_num(in, "npu_cyc=", &npu) || !npu) return 0;
            uint32_t sp = (d * 10u) / npu;          // speedup x10 (32-bit divide: cycles < 400M)
            o = lcd_cat(o, "img "); o = lcd_dec(o, a); *o++ = ' ';
            o = lcd_dec(o, b); *o++ = '>'; o = lcd_dec(o, c);
            o = lcd_cat(o, b == c ? " OK x" : " BAD x");
            o = lcd_dec(o, sp / 10); *o++ = '.'; *o++ = (char)('0' + sp % 10);
            *o = 0;
            return 1;
        }
    } else if (lcd_starts(in, "avg cpu_cyc=")) {       // avg cpu_cyc=.. avg npu_cyc=.. speedup_x100=..
        if (lcd_num(in, "speedup_x100=", &a)) {
            o = lcd_cat(o, "avg speedup x"); o = lcd_x100(o, a); *o = 0;
            return 1;
        }
    } else if (lcd_starts(in, "cpu_only batch=")) {    // cpu_only batch=1   cycles/img=..
        if (lcd_num(in, "batch=", &a) && lcd_num(in, "cycles/img=", &b)) {
            o = lcd_cat(o, "cpu b"); o = lcd_dec(o, a); o = lcd_cat(o, " cyc="); o = lcd_dec(o, b); *o = 0;
            return 1;
        }
    } else if (lcd_starts(in, "npu batch=")) {         // npu batch=16  cycles/img=..
        if (lcd_num(in, "batch=", &a) && lcd_num(in, "cycles/img=", &b)) {
            o = lcd_cat(o, "npu b"); o = lcd_dec(o, a); o = lcd_cat(o, " cyc="); o = lcd_dec(o, b); *o = 0;
            return 1;
        }
    } else if (lcd_starts(in, "speedup_x100 vs cpu:")) {   // batch1=326 batchN=1640
        if (lcd_num(in, "batch1=", &a) && lcd_num(in, "batchN=", &b)) {
            o = lcd_cat(o, "spd x"); o = lcd_x100(o, a); o = lcd_cat(o, " x"); o = lcd_x100(o, b); *o = 0;
            return 1;
        }
    }
    return 0;
}

// Compact a printed line: drop "[niosv] ", collapse spaces, shorten the long names,
// then cut to 20 columns, keeping a trailing PASS/FAIL right-aligned.
static void lcd_fmt(const char *in, char *out) {
    static const char *const from[] = { "cycles/img=", "npu_busy/img=", "speedup_x100", "mismatches", "calls/img=" };
    static const char *const to[]   = { "cyc=",        "busy=",         "spd100",       "mism",       "calls=" };
    char tmp[96];
    int n = 0, i;
    if (lcd_starts(in, "[niosv] ")) in += 8;
    while (*in == ' ') in++;
    if (lcd_special(in, out)) return;
    while (*in && n < 95) {
        if (*in == ' ' && n > 0 && tmp[n - 1] == ' ') { in++; continue; }
        int hit = 0;
        for (i = 0; i < 5; i++) {
            if (lcd_starts(in, from[i])) {
                const char *t = to[i];
                const char *f = from[i];
                while (*t && n < 95) tmp[n++] = *t++;
                while (*f) { in++; f++; }
                hit = 1;
                break;
            }
        }
        if (!hit) tmp[n++] = *in++;
    }
    while (n > 0 && tmp[n - 1] == ' ') n--;
    tmp[n] = 0;
    // keep a trailing PASS / FAIL visible
    int w = n;
    while (w > 0 && tmp[w - 1] != ' ') w--;
    int st = (n - w == 4) && (lcd_starts(tmp + w, "PASS") || lcd_starts(tmp + w, "FAIL"));
    if (st && n > LCD_COLS) {
        for (i = 0; i < LCD_COLS - 5 && i < w; i++) out[i] = tmp[i];
        while (i < LCD_COLS - 4) out[i++] = ' ';
        for (int k = 0; k < 4; k++) out[i++] = tmp[w + k];
        out[i] = 0;
    } else {
        for (i = 0; i < n && i < LCD_COLS; i++) out[i] = tmp[i];
        out[i] = 0;
    }
}

static char lcd_cur[96];
static int  lcd_len;

static void lcd_push_line(const char *s) {
    for (int r = 0; r < 2; r++) for (int c = 0; c <= LCD_COLS; c++) lcd_hist[r][c] = lcd_hist[r + 1][c];
    lcd_fmt(s, lcd_hist[2]);
    for (int r = 0; r < 3; r++) lcd_row_write(r + 1, lcd_hist[r]);
}

// Called for every character the firmware sends to the terminal.
void lcd_putc(char c) {
    if (c == '\r') return;
    if (c == '\n') {
        lcd_cur[lcd_len] = 0;
        if (lcd_len) lcd_push_line(lcd_cur);
        lcd_len = 0;
    } else if (lcd_len < (int)sizeof(lcd_cur) - 1) {
        lcd_cur[lcd_len++] = c;
    }
}

static void lcd_start(void) {
    lcd_hw_init();
    lcd_hist[0][0] = lcd_hist[1][0] = lcd_hist[2][0] = 0;
    lcd_title("RUN ");
    lcd_push_line("DE10-Nano INT8 NPU");
    lcd_push_line("Systolic array 8x8");
}

#endif
