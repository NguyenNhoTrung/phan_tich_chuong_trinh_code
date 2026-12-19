"""Chấm câu trả lời KB11 (200 bài Move, nhánh A+ và C) đến tầng build, rồi so với gpt-4o-mini.

Câu trả lời trong tra_loi/ được đưa vào đúng hàm arms.ARMS của pipeline, thay cho lời gọi LLM. Nhờ vậy cách chấm giống
lượt full_original: giao ước gốc, k=5, budget 3, max-verify 3, rep 0, level build, inner-level rm.

Chạy từ thư mục gốc của repo. <GOI> là folder de_bai_200_bai đã giải nén.

    python3 restep_work/kb11_cham.py kiem-tra --goi <GOI>                  # máy build có cho kết quả giống lượt gốc không
    python3 restep_work/kb11_cham.py dot2     --goi <GOI>                  # tạo đề đợt 2 của nhánh C: de_bai/C2/
    python3 restep_work/kb11_cham.py cham     --goi <GOI> --ten <model>    # build và chấm, chạy lại được
    python3 restep_work/kb11_cham.py so-sanh  --ten <model>                # bảng so sánh: runs/kb11_<model>/SO_SANH.md
"""
from __future__ import annotations

import argparse
import collections
import csv
import json
import os
import shutil
import sys
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))

BANG_NOI = HERE / "kb11_bang_noi.csv"
GOC = HERE / "runs" / "full_original" / "results.jsonl"
P1 = HERE / "p1_full3" / "results.jsonl"
ARMS = {"A+": "Acand", "C": "C"}
MAX_INFRA = 3


class ThieuTraLoi(Exception):
    pass


class DeBaiKhac(Exception):
    pass


def doc_jsonl(p: Path) -> list[dict]:
    return [json.loads(ln) for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()] if p.exists() else []


def bang_noi() -> dict[str, str]:
    with BANG_NOI.open(encoding="utf-8") as f:
        return {r["so"]: r["iid"] for r in csv.DictReader(f)}


class LLMDocFile:
    """Thay cho LLM: trả câu trả lời đã lưu. Đề bài pipeline tạo ra phải khớp đề bài trong gói."""

    def __init__(self, goi: Path, so: str, nhanh: str, capture_dot2: bool = False):
        self.goi, self.so, self.nhanh = goi, so, nhanh
        self.n = 0
        self.json_loi = False
        self.de_dot2 = None
        self.capture_dot2 = capture_dot2

    def chat(self, messages, *, json_mode=False, **_):
        self.n += 1
        thu_muc = self.nhanh if self.n == 1 else f"{self.nhanh}2"
        de = messages[-1]["content"]
        f_de = self.goi / "de_bai" / thu_muc / f"{self.so}.txt"
        f_tl = self.goi / "tra_loi" / thu_muc / f"{self.so}.txt"
        if self.n > 1:
            self.de_dot2 = de
            if self.capture_dot2:
                raise ThieuTraLoi(f"đã tạo đề {thu_muc}/{self.so}")
        if f_de.exists() and f_de.read_text(encoding="utf-8") != de:
            raise DeBaiKhac(f"đề bài {thu_muc}/{self.so} khác đề pipeline tạo ra")
        if not f_tl.exists():
            raise ThieuTraLoi(f"thiếu tra_loi/{thu_muc}/{self.so}.txt")
        out = f_tl.read_text(encoding="utf-8", errors="replace")
        if json_mode:
            try:
                json.loads(out)["ranking"]
            except Exception:  # pipeline gốc khi đó dùng thứ tự của bộ xếp hạng
                self.json_loi = True
        return out


def cau_hinh(level: str):
    from restep_pilot.arms import RunCfg
    return RunCfg(level=level, inner_level="rm", k=5, budget=3, max_verify=3, rep=0, contract="original")


def nap_bai() -> dict:
    from restep_pilot import bench
    return {bench.iid(x): x for x in bench.load_bench()}


# --------------------------------------------------------------------------- kiem-tra

def kiem_tra(args) -> int:
    from restep_pilot import config, harness
    loi = []
    for ten, p in (("dữ liệu benchmark", config.BENCH_JSON), ("RefactoringMiner", config.RM_BIN)):
        if not p.exists():
            loi.append(f"thiếu {ten}: {p}")
    for v, p in config.JAVA_HOMES.items():
        if not Path(p).exists():
            loi.append(f"thiếu JDK {v}: {p}")
    if not shutil.which("mvn"):
        loi.append("thiếu mvn trong PATH")
    if loi:
        print("\n".join("LỖI " + e for e in loi))
        return 1
    if " " in str(config.REPOS_DIR):
        print(f"CẢNH BÁO: đường dẫn có dấu cách, nên chuyển repo sang chỗ khác: {config.REPOS_DIR}")
    ids = set(bang_noi().values())
    can = {"guava": 2, "javaparser": 2, "hibernate-search": 2, "commons-io": 1}
    mau, dem = [], collections.Counter()
    for r in sorted(doc_jsonl(GOC), key=lambda r: ((r.get("verify_seconds") or {}).get("build") or 0, r["iid"])):
        p = r["iid"].split("::")[0]
        if r["iid"] in ids and r.get("official") and r.get("fields") and r["arm"] in ARMS.values() \
                and dem[p] < can.get(p, 0) and r["iid"] not in {m["iid"] for m in mau}:
            mau.append(r)
            dem[p] += 1
    X = nap_bai()
    print(f"Build lại {len(mau)} lời giải của gpt-4o-mini đã đạt ở lượt gốc. Máy phù hợp khi cả {len(mau)} đều đạt.")

    def mot(r):
        v = harness.verify(X[r["iid"]], harness.Fields(kind="move", **r["fields"]), "", up_to="build")
        return r, v

    hong = 0
    with ThreadPoolExecutor(args.workers) as pool:
        for r, v in pool.map(mot, mau):
            hong += not v.official
            print(("ĐẠT  " if v.official else "HỎNG ") + r["iid"][:60] + ("" if v.official else "\n   " + v.message[-300:]),
                  flush=True)
    print(f"{len(mau) - hong}/{len(mau)} đạt." + (" Chưa được chấm trên máy này: sửa môi trường trước." if hong else
                                                  " Có thể chấm trên máy này."))
    return 1 if hong else 0


# --------------------------------------------------------------------------- dot2, cham

def chay_bai(goi, so, nhanh, x, level, replay_round1=False, capture_dot2=False):
    from restep_pilot import arms
    llm = LLMDocFile(goi, so, nhanh, capture_dot2)
    try:
        cfg = cau_hinh(level)
        try:
            r = arms.ARMS[ARMS[nhanh]](x, llm, cfg)
        except DeBaiKhac:
            if not replay_round1 or llm.n != 1:
                raise
            # Some platforms omitted subclass signals when the original package was made.
            # Replay is accepted only if the rebuilt prompt matches the packaged prompt exactly.
            cfg.rank_subclasses = False
            llm = LLMDocFile(goi, so, nhanh, capture_dot2)
            r = arms.ARMS[ARMS[nhanh]](x, llm, cfg)
        r.update(so=so, rep=0, json_loi=llm.json_loi)
        return r, llm
    except (ThieuTraLoi, DeBaiKhac) as e:
        return {"so": so, "arm": ARMS[nhanh], "thieu": str(e)}, llm
    except Exception as e:  # noqa: BLE001
        return {"so": so, "arm": ARMS[nhanh], "error": f"{type(e).__name__}: {e}"[:500]}, llm


def lay_so(args) -> dict[str, str]:
    b = bang_noi()
    return {s: b[s] for s in args.so.split(",")} if args.so else b


def dot2(args) -> int:
    goi, X, b = Path(args.goi), nap_bai(), lay_so(args)
    de = goi / "de_bai" / "C2"
    de.mkdir(parents=True, exist_ok=True)
    (goi / "tra_loi" / "C2").mkdir(parents=True, exist_ok=True)
    n2, loi = [], []
    with ThreadPoolExecutor(args.workers) as pool:
        fut = {pool.submit(chay_bai, goi, so, "C", X[i], "rm", args.replay_round1, True): so for so, i in b.items()}
        for f in as_completed(fut):
            so, (r, llm) = fut[f], f.result()
            if llm.de_dot2 is not None:
                prompt = de / f"{so}.txt"
                reply = goi / "tra_loi" / "C2" / prompt.name
                if reply.exists() and (not prompt.exists() or prompt.read_text(encoding="utf-8") != llm.de_dot2):
                    loi.append(f"{so}: câu trả lời C2 đã lưu không có đề khớp")
                    continue
                prompt.write_text(llm.de_dot2, encoding="utf-8")
                n2.append(so)
            elif problem := r.get("thieu") or r.get("error") or r.get("infra_error") or r.get("skipped"):
                loi.append(f"{so}: {problem}")
    if args.replay_round1 and not loi:
        stale = {p.stem for p in de.glob("[0-9]*.txt")} - set(n2)
        loi.extend(f"{so}: đề C2 đã lưu không được tạo lại" for so in sorted(stale & b.keys()))
    print(f"Đợt 2: {len(n2)} đề trong {de}: {' '.join(sorted(n2))}")
    if loi:
        print(f"{len(loi)} bài chưa xử lý được:\n" + "\n".join(sorted(loi)))
    return 1 if loi else 0


def cham(args) -> int:
    goi, X, b = Path(args.goi), nap_bai(), lay_so(args)
    out = HERE / "runs" / f"kb11_{args.ten}" / "results.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    info = goi / "tra_loi" / "THONG_TIN_MODEL.txt"
    if info.exists():
        shutil.copy(info, out.parent / info.name)
    xong = {(r["so"], r["arm"]) for r in doc_jsonl(out) if not r.get("infra_error")}
    viec = [(so, n) for so in b for n in ARMS if (so, ARMS[n]) not in xong]
    print(f"Đã xong {len(b) * 2 - len(viec)}/{len(b) * 2}, còn {len(viec)}", flush=True)
    khoa, chua = threading.Lock(), []
    for lan in range(1, MAX_INFRA + 1):
        lai = []
        with out.open("a", encoding="utf-8") as fh, ThreadPoolExecutor(args.workers) as pool:
            fut = {pool.submit(chay_bai, goi, so, n, X[b[so]], "build", args.replay_round1): (so, n)
                   for so, n in viec}
            for k, f in enumerate(as_completed(fut), 1):
                so, n = fut[f]
                r, _ = f.result()
                if r.get("thieu") or r.get("error"):
                    chua.append(f"{n}/{so}: {r.get('thieu') or r['error']}")
                    tt = "BỎ"
                else:
                    with khoa:
                        fh.write(json.dumps(r, ensure_ascii=False, default=str) + "\n")
                        fh.flush()
                    tt = "HẠ TẦNG" if r.get("infra_error") else ("ĐẠT" if r.get("official") else "TRƯỢT")
                    if r.get("infra_error"):
                        lai.append((so, n))
                print(f"[lần {lan}] [{k}/{len(viec)}] {n:2s} {so} {tt} {r.get('level_reached', '')}", flush=True)
                if args.checkpoint and k % 10 == 0:
                    try:
                        shutil.copyfile(out, args.checkpoint)
                    except OSError as e:
                        print(f"Chưa lưu được checkpoint sau {k} lượt chấm: {e}", file=sys.stderr, flush=True)
        viec = lai
        if not viec:
            break
    if chua:
        print(f"{len(chua)} bản ghi chưa chấm được:\n" + "\n".join(sorted(chua)))
    if viec:
        print(f"{len(viec)} bản ghi vẫn lỗi hạ tầng sau {MAX_INFRA} lần: {viec}. Sửa môi trường rồi chạy lại đúng lệnh này.")
    return 1 if chua or viec else 0


# --------------------------------------------------------------------------- so-sanh

def mcnemar(b: int, c: int) -> float:
    n = b + c
    return min(1.0, 2 * sum(comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n) if n else 1.0


def hop_le(p: Path, ids: set) -> dict:
    d = {}
    for r in doc_jsonl(p):
        if r.get("iid") in ids and r.get("arm") in ARMS.values() and not (
                r.get("infra_error") or r.get("error") or r.get("skipped")) and r.get("official") is not None:
            d[r["iid"], r["arm"]] = r
    return d


def phay(x: float, kieu: str = ".1f") -> str:
    return format(x, kieu).replace(".", ",")


def dong(ten, d, tap) -> tuple[str, int]:
    a = {i: bool(d[i, "Acand"]["official"]) for i in tap}
    c = {i: bool(d[i, "C"]["official"]) for i in tap}
    them, mat = sum(c[i] and not a[i] for i in tap), sum(a[i] and not c[i] for i in tap)
    p = mcnemar(them, mat)
    n = len(tap) or 1
    s = (f"| {ten} | {len(tap)} | {sum(a.values())} ({phay(100 * sum(a.values()) / n)}%) | {sum(c.values())} "
            f"({phay(100 * sum(c.values()) / n)}%) | +{them} / −{mat} | {phay(100 * (them - mat) / n, '+.1f')} điểm % | "
            f"{'< 0,0001' if p < 1e-4 else phay(p, '.4f')} |")
    return s, them - mat


def so_sanh(args) -> int:
    ids = set(bang_noi().values())
    run = HERE / "runs" / f"kb11_{args.ten}"
    if not (run / "results.jsonl").exists():
        sys.exit(f"chưa có {run / 'results.jsonl'}: chạy lệnh cham trước")
    moi, goc = hop_le(run / "results.jsonl", ids), hop_le(GOC, ids)
    du = [i for i in sorted(ids) if all((i, a) in d for d in (moi, goc) for a in ARMS.values())]
    n_moi = sum(all((i, a) in moi for a in ARMS.values()) for i in ids)
    dev = {r["iid"] for r in doc_jsonl(P1) if r.get("dev_official")}
    dau = ["| Model | Số bài | A+ đạt | C đạt | C thắng / thua A+ | Chênh C − A+ | McNemar p |", "|---|---|---|---|---|---|---|"]
    out = [f"# KB11: {args.ten} so với gpt-4o-mini", "",
           "Đạt = RefactoringMiner nhận ra đúng loại và build của benchmark qua. Chỉ tính bài mà cả hai model đều có kết quả "
           "hợp lệ ở cả hai nhánh.", ""]
    if n_moi < len(ids):
        out += [f"CHƯA ĐỦ: {args.ten} mới có {n_moi}/{len(ids)} bài hợp lệ. Chưa dùng bảng này để kết luận.", ""]
    for ten, tap in ((f"Tất cả ({len(du)} bài)", du),
                     ("Chỉ bài mà lời giải của developer đạt", [i for i in du if i in dev])):
        l1, e1 = dong("gpt-4o-mini", goc, tap)
        l2, e2 = dong(args.ten, moi, tap)
        out += [f"## {ten}", "", *dau, l1, l2, "",
                f"Số bài C hơn A+ (thắng trừ thua): gpt-4o-mini {e1:+d}, {args.ten} {e2:+d}.", ""]
    out += ["## Theo dự án (số bài đạt)", "", f"| Dự án | Số bài | A+ gpt-4o-mini | C gpt-4o-mini | A+ {args.ten} | C {args.ten} |",
            "|---|---|---|---|---|---|"]
    for p in sorted({i.split("::")[0] for i in du}):
        t = [i for i in du if i.split("::")[0] == p]
        so = [sum(bool(d[i, a]["official"]) for i in t) for d in (goc, moi) for a in ("Acand", "C")]
        out.append(f"| {p} | {len(t)} | " + " | ".join(map(str, so)) + " |")
    C = [r for (i, a), r in moi.items() if a == "C"]
    out += ["", f"## Kiểm tra của {args.ten}", "",
            f"- Bài C dùng đường dự phòng (model tự viết mã): {sum(r.get('route') == 'fallback' for r in C)}",
            f"- Bài C trả JSON hỏng, pipeline dùng thứ tự của bộ xếp hạng: {sum(bool(r.get('json_loi')) for r in C)}",
            f"- Bài A+ sai định dạng hoặc trả lời không cần refactor: "
            f"{sum(r['passed'].get('parse') is False for (i, a), r in moi.items() if a == 'Acand')}", ""]
    (run / "SO_SANH.md").write_text("\n".join(out), encoding="utf-8")
    print("\n".join(out))
    return 1 if n_moi < len(ids) else 0


def main():
    ap = argparse.ArgumentParser(description="Chấm KB11")
    sub = ap.add_subparsers(dest="lenh", required=True)
    for ten, fn in (("kiem-tra", kiem_tra), ("dot2", dot2), ("cham", cham), ("so-sanh", so_sanh)):
        p = sub.add_parser(ten)
        p.set_defaults(fn=fn)
        if ten != "so-sanh":
            p.add_argument("--workers", type=int, default=2, help="số build song song; tăng khi máy nhiều nhân và RAM")
        if ten in ("dot2", "cham"):
            p.add_argument("--goi", required=True)
            p.add_argument("--so", help="chỉ chạy các số này, vd 018,019")
            p.add_argument("--replay-round1", action="store_true", help="thử tái tạo đề cũ với cách xếp hạng không dùng subclass")
        if ten == "kiem-tra":
            p.add_argument("--goi")
        if ten in ("cham", "so-sanh"):
            p.add_argument("--ten", required=True, help="tên ngắn của model, vd gpt4o, llama70b")
        if ten == "cham":
            p.add_argument("--checkpoint", type=Path, help="lưu tiến độ chấm sau mỗi 10 lượt")
    args = ap.parse_args()
    sys.exit(args.fn(args))


if __name__ == "__main__":
    main()
