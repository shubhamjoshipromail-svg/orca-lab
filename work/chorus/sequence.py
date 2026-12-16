import random
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.nn.utils.rnn import pad_sequence, pack_padded_sequence


class SeqGRU(nn.Module):
    def __init__(self, V, D=48, H=64, use_type=True, T=16):
        super().__init__()
        self.use_type = use_type
        self.te = nn.Embedding(V, T) if use_type else None
        self.gru = nn.GRU(D + (T if use_type else 0), H, batch_first=True)
        self.out = nn.Linear(H, V)

    def forward(self, x, ty, L):
        if self.use_type:
            x = torch.cat([x, self.te(ty)], -1)
        p = pack_padded_sequence(x, L, batch_first=True, enforce_sorted=False)
        _, h = self.gru(p)
        h = h[-1]
        return self.out(h), h


def sequence(train, test, seed=0, epochs=30, H=64, bs=32, lr=3e-3,
             out_pt="sequence.pt", out_npz="contexts.npz"):
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed)
    torch.set_num_threads(1); torch.use_deterministic_algorithms(True)
    vocab = sorted({c for b in train for _, c, _ in b}) + ["<UNK>"]
    w2i = {w: i for i, w in enumerate(vocab)}
    V, U = len(vocab), len(vocab) - 1
    A = np.stack([np.asarray(e, np.float32) for b in train for _, _, e in b])
    mu, sd = A.mean(0), A.std(0) + 1e-6  # train-only statistics

    def prep(bouts):
        ex = []
        for b in bouts:
            if len(b) < 2:
                continue
            E = torch.tensor((np.stack([np.asarray(e, np.float32) for _, _, e in b]) - mu) / sd)
            T = torch.tensor([w2i.get(c, U) for _, c, _ in b], dtype=torch.long)
            names = [vocab[i] for i in T.tolist()]
            for t in range(1, len(b)):  # history = events 0..t-1 only, target = t
                ex.append(dict(X=E[:t], T=T[:t], y=int(T[t]), id=str(b[t][0]),
                               ctx=">".join(names[:t]), prev=int(T[t - 1]), n=t))
        return ex

    tr = prep(train)
    te = [e for e in prep(test) if e["n"] >= 2]  # prefixes with >=2 calls

    def batch(exs, shuf, rng):
        Xs, Ts = [], []
        for e in exs:
            o = np.arange(e["n"])
            if shuf and e["n"] > 2:
                o[:-1] = rng.permutation(e["n"] - 1)  # keep final current event in place
            o = torch.as_tensor(o)
            Xs.append(e["X"][o]); Ts.append(e["T"][o])
        L = torch.tensor([e["n"] for e in exs], dtype=torch.long)
        y = torch.tensor([e["y"] for e in exs], dtype=torch.long)
        return pad_sequence(Xs, batch_first=True), pad_sequence(Ts, batch_first=True), L, y

    rows, ctxs, states = [], {}, {}

    def add(name, LP):
        for e, lp in zip(te, LP):
            p = int(np.argmax(lp))
            rows.append(dict(id=e["id"], model=name, correct=bool(p == e["y"]),
                             nll=float(-lp[e["y"]]), pred=vocab[p], truth=vocab[e["y"]],
                             context=e["ctx"]))

    specs = {"gru": (True, False), "gru_shuffled": (True, True), "gru_audio": (False, False)}
    for name, (ut, sh) in specs.items():
        torch.manual_seed(seed)
        rng = np.random.default_rng(seed)
        m = SeqGRU(V, H=H, use_type=ut)
        opt = torch.optim.Adam(m.parameters(), lr)
        for ep in range(epochs):
            m.train()
            idx = rng.permutation(len(tr))
            for i in range(0, len(tr), bs):
                x, t, L, y = batch([tr[j] for j in idx[i:i + bs]], sh, rng)
                loss = F.cross_entropy(m(x, t, L)[0], y)
                opt.zero_grad(); loss.backward()
                nn.utils.clip_grad_norm_(m.parameters(), 1.0)
                opt.step()
        m.eval()
        states[name] = {k: v.clone() for k, v in m.state_dict().items()}
        if te:
            with torch.no_grad():
                x, t, L, y = batch(te, sh, np.random.default_rng(seed + 1))
                lg, h = m(x, t, L)
            add(name, F.log_softmax(lg, -1).numpy())
            ctxs[name] = h.numpy()

    cu = np.ones(V)  # add-one smoothed unigram over train targets
    cb = np.zeros((V, V))
    for e in tr:
        cu[e["y"]] += 1
        cb[e["prev"], e["y"]] += 1
    pu = cu / cu.sum()
    a = 1.0
    pm = (cb + a * pu) / (cb.sum(1, keepdims=True) + a)  # Markov backed off to unigram
    if te:
        add("unigram", np.tile(np.log(pu), (len(te), 1)))
        add("markov1", np.log(np.stack([pm[e["prev"]] for e in te])))

    torch.save({"vocab": vocab, "mu": mu, "sd": sd, "H": H, "models": states,
                "unigram": pu, "markov1": pm, "seed": seed}, out_pt)
    np.savez(out_npz, ids=np.array([e["id"] for e in te]),
             context=np.array([e["ctx"] for e in te]), **ctxs)
    df = pd.DataFrame(rows, columns=["id", "model", "correct", "nll", "pred", "truth", "context"])
    if len(df):
        print(df.groupby("model")[["nll", "correct"]].mean())
    return df


