"""The sums of the tab "Will it fit?" (parts/52_js_fm_lab.js), in MB, against the measured grid in card.json. usage: python lesson13/calc.py"""
import json, os
def peak(B, T, d, L, V, ck):
    H = d / 64; BT = B * T; P = V*d + T*d + L*(12*d*d + 13*d) + 2*d; W = 33554432 / 4; blk = BT * (16*d + 4 + H); inp = BT*d if ck else blk; made = blk - BT*d if ck else 0; way = 5*BT*d; sc = BT*V; sb = 12*d*d + 13*d
    m = [sc + L*inp + 2*BT*d + BT*V + 2*BT*V, sc + V*d + 4*d*d + L*inp + made + way + W, sc + V*d + (L-1)*sb + 4*d*d + inp + made + way + W, sc + 2*P, sc + P + BT*d + W]
    return 4 * (3*P + max(m)) / 1e6
if __name__ == '__main__':
    print(f'small {peak(8,64,256,4,43,0):.1f} (109.2)  64: {peak(64,64,256,4,43,0):.1f} (363.6)  again {peak(64,64,256,4,43,1):.1f} (174.5)  1: {peak(1,64,256,4,43,0):.1f} (84.9)  V {peak(8,64,256,4,50257,0):.1f} (543.3)  w512 {peak(64,64,512,4,43,0):.1f} (772.3)  {peak(64,64,512,4,43,1):.1f} (407.9 or 405.1)  w1024 {peak(64,64,1024,4,43,0):.1f} (1816) {peak(64,64,1024,4,43,1):.1f} (1161)')
    for g in json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/card.json')).get('grid', []):
        c = peak(g['batch_size'], g['block_size'], g['d_model'], g['n_layer'], g['vocab_size'], g['again']); print({k: g[k] for k in ('batch_size', 'block_size', 'd_model', 'n_layer', 'vocab_size', 'again')}, round(g['peak'], 1), round(c, 1), f"{100 * (c / g['peak'] - 1):+.1f}%")
