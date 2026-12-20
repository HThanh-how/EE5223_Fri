#!/usr/bin/env python3
"""Check LeNet-5 INT8 with tiny-NPU requant limits (scale 8-bit unsigned, shift 8-bit).
Bit-exact model of fw/cnn.c data path; compares original (INT16 mult) vs 8-bit scale."""
import re, sys, numpy as np
src = open("fw/model_cnn.h", encoding="utf-8").read()
def arr(name):
    m = re.search(r"%s(?:\[\d+\])+[^=]*=\s*\{(.*?)\};" % re.escape(name), src, re.S)
    return np.array([int(x) for x in re.findall(r"-?\d+", m.group(1))], dtype=np.int64)
def const(n): return int(re.search(r"#define %s (\d+)" % n, src).group(1))
L = {}
for n, K, C, Kp, Cp in [("CONV1", 25, 6, 32, 8), ("CONV2", 150, 16, 152, 16), ("FC1", 256, 120, 256, 120), ("FC2", 120, 84, 120, 88), ("FC3", 84, 10, 88, 16)]:
    w = arr("W_" + n.lower().replace("conv", "conv").replace("fc", "fc")).reshape(Kp, Cp)
    b = arr("B_" + n.lower())
    L[n] = dict(W=w, B=b, mult=const(n + "_MULT"), shift=const(n + "_SHIFT"), K=K, C=C, Kp=Kp, Cp=Cp)
IMG = arr("IMG_CNN").reshape(-1, 784); LAB = arr("LABEL_CNN"); GOLD = arr("GOLD_CNN").reshape(-1, 10)

def rq(acc, mult, shift):
    return np.clip((acc * mult + (1 << (shift - 1))) >> shift, -128, 127)
def gemm(X, l, relu, mult, shift):
    Y = rq(X.astype(np.int64) @ l["W"] + l["B"], mult, shift)
    return np.maximum(Y, 0) if relu else Y
def pool(Y, h, c):  # Y [h*h][c] -> [c][h/2][h/2]
    Y = Y.reshape(h, h, c); o = np.maximum.reduce([Y[0::2, 0::2], Y[0::2, 1::2], Y[1::2, 0::2], Y[1::2, 1::2]])
    return o.transpose(2, 0, 1)
def infer(img, cfg):
    xq = (img >> 1).reshape(28, 28).astype(np.int64)
    X1 = np.zeros((576, 32), np.int64)
    for y in range(24):
        for x in range(24): X1[y*24+x, :25] = xq[y:y+5, x:x+5].reshape(-1)
    Y1 = gemm(X1, L["CONV1"], 1, *cfg["CONV1"])[:, :6]; fm1 = pool(Y1, 24, 6)
    X2 = np.zeros((64, 152), np.int64)
    for y in range(8):
        for x in range(8): X2[y*8+x, :150] = fm1[:, y:y+5, x:x+5].reshape(-1)
    Y2 = gemm(X2, L["CONV2"], 1, *cfg["CONV2"])[:, :16]; flat = pool(Y2, 8, 16).reshape(-1)
    y3 = gemm(flat[None], L["FC1"], 1, *cfg["FC1"])[0]
    y3 = np.concatenate([y3, np.zeros(L["FC2"]["Kp"] - len(y3), np.int64)])
    y4 = gemm(y3[None], L["FC2"], 1, *cfg["FC2"])[0]
    y4 = np.concatenate([y4, np.zeros(L["FC3"]["Kp"] - len(y4), np.int64)])
    return gemm(y4[None], L["FC3"], 0, *cfg["FC3"])[0][:10]
def fit8(mult, shift):
    # scale = round(mult / 2^k) in [128,255]; shift' = shift - k
    k = 0
    while (mult >> k) > 255: k += 1
    return int(round(mult / (1 << k))), shift - k
orig = {n: (l["mult"], l["shift"]) for n, l in L.items()}
new = {n: fit8(*orig[n]) for n in L}
print("layer  orig(mult,shift)  ->  8-bit(scale,shift)  rel.err")
for n in L: print(n, orig[n], new[n], "%.3f%%" % (100 * abs(new[n][0] / 2 ** new[n][1] / (orig[n][0] / 2 ** orig[n][1]) - 1)))
okg = 0
for i in range(len(IMG)):
    a = infer(IMG[i], orig); b = infer(IMG[i], new)
    okg += int((a == GOLD[i]).all())
    print("img", i, "label", LAB[i], "orig_pred", a.argmax(), "new_pred", b.argmax(), "max|dlogit|", np.abs(a - b).max(), "orig==GOLD", bool((a == GOLD[i]).all()))
print("model matches GOLD for %d/%d images" % (okg, len(IMG)))
