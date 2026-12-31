"""Prediction methods. Each takes H (T x N 0/1 matrix, oldest first), wd (weekday per draw), next weekday,
and returns N scores using past draws only. The 6 highest scores are the prediction.
Add a hypothesis by adding a function with @method; it is backtested on all history and then scored live."""
import hashlib
import numpy as np
METHODS = {}
def method(name):
    def deco(f): METHODS[name] = f; return f
    return deco
def ew(H, h):
    w = 0.5 ** (np.arange(len(H))[::-1] / h); return w @ H
def gap(H):
    T = len(H); rev = H[::-1]; g = rev.argmax(0).astype(float); g[~rev.any(0)] = T; return g

@method("ngẫu nhiên (đối chứng)")
def _(H, wd, nw): return np.random.default_rng(int(hashlib.sha256(H[-50:].tobytes()).hexdigest()[:12], 16)).random(H.shape[1])
@method("số nóng toàn lịch sử")
def _(H, wd, nw): return H.sum(0).astype(float)
@method("số nguội toàn lịch sử")
def _(H, wd, nw): return -H.sum(0).astype(float)
for k in (10, 30, 100):
    method(f"số nóng {k} kỳ")(lambda H, wd, nw, k=k: H[-k:].sum(0) + 1e-4 * H.sum(0))
    method(f"số nguội {k} kỳ")(lambda H, wd, nw, k=k: -H[-k:].sum(0) - 1e-4 * H.sum(0))
@method("lâu chưa ra")
def _(H, wd, nw): return gap(H)
@method("vừa mới ra")
def _(H, wd, nw): return -gap(H) + 1e-4 * H.sum(0)
@method("đà tăng (EWMA 20)")
def _(H, wd, nw): return ew(H, 20)
@method("Markov: số hay ra sau kỳ trước")
def _(H, wd, nw):
    A = H[:-1].astype(float).T @ H[1:]; return (A[H[-1] > 0] / np.maximum(H[:-1].sum(0)[H[-1] > 0], 1)[:, None]).sum(0)
@method("Markov 2: số hay ra sau 2 kỳ")
def _(H, wd, nw):
    A = H[:-2].astype(float).T @ H[2:]; return A[H[-2] > 0].sum(0)
@method("cặp số đi cùng kỳ trước")
def _(H, wd, nw):
    A = H.astype(float).T @ H; np.fill_diagonal(A, 0); return A[H[-1] > 0].sum(0)
@method("lặp lại kỳ cách 5 (vụ #1420/#1425)")
def _(H, wd, nw): return H[-5] + 1e-4 * H.sum(0)
@method("theo thứ trong tuần")
def _(H, wd, nw): return H[wd == nw].sum(0) + 1e-4 * H.sum(0)
@method("số liền kề kỳ trước")
def _(H, wd, nw):
    p = H[-1].astype(float); return np.roll(p, 1) + np.roll(p, -1) + 1e-4 * H.sum(0)
@method("láng giềng gần nhất (kỳ giống nhất)")
def _(H, wd, nw):
    sim = H[:-1].astype(float) @ H[-1]; return (3.0 ** sim) @ H[1:]
@method("chu kỳ Fourier")
def _(H, wd, nw):
    n = min(len(H), 512); X = H[-n:] - H[-n:].mean(0); F = np.fft.rfft(X, axis=0); P = np.abs(F); P[0] = 0
    k = P.argmax(0); c = F[k, np.arange(H.shape[1])]
    return np.real(c * np.exp(2j * np.pi * k * n / n)) / n
@method("học máy (hồi quy logistic)")
def _(H, wd, nw):
    n = min(len(H) - 101, 300)
    def feats(t):  # features known before draw t
        P = H[:t]; return np.stack([P[-10:].mean(0), P[-30:].mean(0), P[-100:].mean(0), np.minimum(gap(P[-60:]), 60) / 60, P[-1], P[-2], P[-5]], 1)
    if n < 50: return H.sum(0).astype(float)
    ts = range(len(H) - n, len(H), 3); X = np.concatenate([feats(t) for t in ts]); y = np.concatenate([H[t] for t in ts]).astype(float)
    mu, sd = X.mean(0), X.std(0) + 1e-9; Z = np.c_[np.ones(len(X)), (X - mu) / sd]
    w = np.linalg.solve(Z.T @ Z + 10 * np.eye(Z.shape[1]), Z.T @ (y - y.mean()))
    return np.c_[np.ones(H.shape[1]), (feats(len(H)) - mu) / sd] @ w

def top6(s): return sorted((np.argsort(-np.asarray(s, float), kind="stable")[:6] + 1).tolist())
