"""Prompt cho các nhánh.

Nhánh A dùng **nguyên văn prompt đã lưu** trong file kết quả simple prompt GPT-4o-mini khi có (684/1.099 instance, 62,2%):
đó là prompt thực sự sinh ra số của paper. Khi không có bản lưu thì dựng lại từ template theo dạng đa số của prompt
đã lưu (không có Call Relationship) và ghi `prompt_source = "rendered"` để tách khi phân tích.
"""
from __future__ import annotations

import glob
import json
import re
from functools import lru_cache
from pathlib import Path

from . import config
from . import bench

TASK = ("You are an expert software engineer. You are given a code to be refactored. The objective is to refactor "
        "this code by performing given refactoring operation. This refactoring will improve code readability, "
        "maintainability, and modularity.")

PROMPT_FILE = {
    "Extract Method": "extract_method_baseline_prompt.txt",
    "Inline Method": "inline_method_baseline_prompt.txt",
    "Move Method": "move_method_prompt_baseline.txt",
    "Move And Rename Method": "move_and_rename_method_baseline_prompt.txt",
    "Extract And Move Method": "extract_and_move_method_baseline_prompt.txt",
    "Move And Inline Method": "move_and_inline_baseline_prompt.txt",
}


STATIC_LINE = {
    "Move Method": "The moved method code should be updated to the public static method.",
    "Move And Rename Method": "The moved method code should be updated to the public static method.",
    "Extract And Move Method": "The extracted method code should be the public static method.",
}


@lru_cache(maxsize=1)
def stored_prompts() -> dict[str, str]:
    out = {}
    bid = bench.bench_by_id()
    for f in glob.glob(str(config.RESULTS_DIR / "simple prompt" / "gpt-4o-mini" / "*.json")):
        for r in json.loads(Path(f).read_text(encoding="utf-8")):
            if r.get("prompt") and r.get("uniqueId") in bid:
                out.setdefault(bench.iid(bid[r["uniqueId"]]), r["prompt"])
    return out


def _render(x: dict, project_structure: list[str] | None) -> str:
    tpl = (config.PROMPT_DIR / PROMPT_FILE[x["type"]]).read_text(encoding="utf-8")
    # Dựng theo dạng ĐA SỐ của prompt đã lưu (~87%): giữ "Code to be Refactored:", bỏ khối Call Relationship,
    # KHÔNG thêm bước "No need to refactor" (chỉ ~13% prompt lưu có bước này). Sửa 15/11/2026: bản cũ dựng theo
    # dạng thiểu số làm nhánh LLM trượt hàng loạt trên bài không có prompt lưu (guava, gson, zxing...).
    tpl = re.sub(r"Call Relationship:\n\{call_relationship\}\n\n", "", tpl)
    line = STATIC_LINE.get(x["type"])
    if line and line not in tpl:
        # Sửa 25/11/2026: mọi prompt đã lưu của Move, Move And Rename, Extract And Move (100%, 276/276) có thêm dòng
        # yêu cầu public static ngay trước dòng "The refactored method code should use the moved class...", nhưng
        # template trong bộ dữ liệu không có. Thiếu dòng này làm test định dạng prompt trượt (146/200 khớp).
        k = tpl.find("The refactored method code should use the moved class")
        if k >= 0:
            tpl = tpl[:k] + line + "\n" + tpl[k:]
    return tpl.format(
        task_description=TASK,
        code_to_refactor=x["sourceCodeBeforeRefactoring"].strip(),
        class_content=x["sourceCodeBeforeForWhole"].strip(),
        refactoring_operation=x["type"],
        project_structure=str(project_structure or []),
        file_path_before_refactoring=x["filePathBefore"],
        call_relationship="",
    )


MOVE_TYPES = ("Move Method", "Move And Rename Method")

# Chế độ extended: cho LLM đúng khả năng biểu diễn mà engine có (đích là kiểu lồng / kiểu bao ngoài, kể cả cùng
# file). Không đổi định dạng 3 khối: tên kiểu đích đọc từ vỏ `class X { ... }` của khối moved_class_code.
EXTENDED_NOTE = (
    "Note: the target class may also be a nested (inner) class or an enclosing (outer) class, including one "
    "declared in the same file as the code to be refactored. In that case output that file's path as "
    "target_file_path, and write moved_class_code as `class <TargetClassSimpleName> { <moved method> }` "
    "using the simple name of the exact (possibly nested) class that receives the method.\n")


def extend_prompt(prompt: str, x: dict, contract: str) -> str:
    if contract != "extended" or x["type"] not in MOVE_TYPES:
        return prompt
    k = prompt.rfind("2. If")
    return prompt[:k] + EXTENDED_NOTE + "\n" + prompt[k:] if k >= 0 else prompt + "\n" + EXTENDED_NOTE


def baseline_prompt(x: dict, project_structure: list[str] | None = None,
                    contract: str = "original") -> tuple[str, str]:
    """Prompt nhánh A. contract='extended' chỉ thêm EXTENDED_NOTE (Move/Move And Rename), còn lại giữ nguyên."""
    p = stored_prompts().get(bench.iid(x))
    src = "stored"
    if not p:
        p, src = _render(x, project_structure), "rendered"
    if contract == "extended" and x["type"] in MOVE_TYPES:
        return extend_prompt(p, x, contract), src + "+ext"
    return p, src


# OpenRouter tự ước tính token (~4,05 ký tự/token, cao hơn o200k_base thật ~15%: 528k ký tự = 113,8k token thật nhưng
# OpenRouter tính 130,5k) và từ chối > 128k trước khi gửi tới model; paper gọi thẳng OpenAI nên không gặp. Thực nghiệm 16/11:
# prompt <= 460k ký tự chạy được, >= 510k bị HTTP 400. Chỉ cắt prompt > TRUNC_TRIGGER_CHARS (giữ nguyên văn mọi prompt
# đã chạy được); khi cắt thì cắt xuống MAX_PROMPT_CHARS (~99k token) để còn chỗ cho đầu ra 4.096 token, khối ứng
# viên/quyết định và tối đa 3 lượt phản hồi của CFL.
TRUNC_TRIGGER_CHARS = 470_000
MAX_PROMPT_CHARS = 400_000
_PS_RE = re.compile(r"(Project Structure:\n)(\[.*?\])(\n)", re.S)


def fit_context(prompt: str, x: dict, max_chars: int = MAX_PROMPT_CHARS) -> str:
    """Cắt khối "Project Structure" khi prompt vượt context của model (vd hibernate-orm: ~500k ký tự, ~130k token
    -> OpenRouter HTTP 400). Chỉ khối này bị cắt; code, class content, chỉ dẫn giữ nguyên. Giữ các file gần
    file nguồn nhất (chung tiền tố thư mục dài nhất), xuất theo thứ tự gốc, kèm ghi chú số file bị bỏ.
    Prompt không vượt ngưỡng được trả về nguyên văn (khóa cache LLM không đổi)."""
    if len(prompt) <= TRUNC_TRIGGER_CHARS:
        return prompt
    m = _PS_RE.search(prompt)
    if not m:
        return prompt
    import ast
    try:
        files = ast.literal_eval(m.group(2))
    except (ValueError, SyntaxError):
        return prompt
    if not isinstance(files, list) or not files:
        return prompt
    room = max_chars - (len(prompt) - len(m.group(2))) - 200
    src_dirs = x.get("filePathBefore", "").split("/")[:-1]

    def shared(path: str) -> int:
        n = 0
        for a, b in zip(src_dirs, path.split("/")[:-1]):
            if a != b:
                break
            n += 1
        return n
    order = sorted(range(len(files)), key=lambda i: (-shared(files[i]), i))
    keep, used = set(), 2
    for i in order:
        cost = len(repr(files[i])) + 2
        if used + cost > room:
            break
        keep.add(i)
        used += cost
    kept = [f for i, f in enumerate(files) if i in keep]
    note = (f"\n(Project structure truncated to fit the model context: showing {len(kept)} of {len(files)} "
            f"files, those closest to the file being refactored.)")
    return prompt[:m.start(2)] + str(kept) + note + prompt[m.end(2):]


def candidate_lines(cands: list, k: int) -> list[str]:
    """Danh sách ứng viên dạng văn bản, DÙNG CHUNG cho nhánh C (decide_prompt) và A+cand: hai nhánh thấy y hệt."""
    lines = []
    for i, c in enumerate(cands[:k]):
        why = ", ".join(f"{kk}={v}" for kk, v in c.feats.items() if v)
        tn = getattr(c, "type_name", None)
        lines.append(f"[{i}] {c.path}" + (f"  class {tn}" if tn else "") + f"   ({why})")
        if getattr(c, "summary", ""):
            lines.append(f"     {c.summary}")
    return lines


def candidates_block(cands: list, k: int) -> str:
    """Nhánh A+cand: cùng danh sách ứng viên (cùng thứ tự, cùng k, cùng chú thích) mà nhánh C thấy.
    LLM vẫn tự viết mã; chỉ thông tin đầu vào được cân bằng với C."""
    return ("Candidate target classes (already checked: they exist and the move is mechanically feasible):\n"
            + "\n".join(candidate_lines(cands, k)) + "\n\n")


def decision_block(x: dict, d: bench.DevDecision, *, target_path: str | None = None,
                   new_name: str | None = None, who: str = "fixed", target_type: str | None = None,
                   contract: str = "original") -> str:
    """Khối 'quyết định đã chốt' chèn vào trước Instructions. Dùng cho B (developer) và C-fallback (LLM)."""
    lines = ["Decision (already made, follow it exactly; do not choose differently):"]
    t = x["type"]
    if t in ("Move Method", "Move And Rename Method"):
        lines.append(f"- Target file path: {target_path or d.target_path}")
        if contract == "extended":
            tt = target_type if target_path else (target_type or d.target_class)
            if tt:
                lines.append(f"- Target class: {tt}")
        if t == "Move And Rename Method":
            lines.append(f"- New method name: {new_name or d.new_name}")
    elif t == "Extract And Move Method":
        cls = d.target_class or ""
        lines.append(f"- Move the extracted method to class: {cls}")
        lines.append(f"- Extracted method name: {new_name or d.new_name}")
        if d.extracted_code:
            lines.append("- The extracted method must contain exactly these statements (body):\n" +
                         _body_of(d.extracted_code))
    elif t == "Extract Method":
        # Sửa 16/11/2026: bản cũ đưa thân method của developer SAU commit và không nhắc định dạng -> LLM để method
        # mới làm khối cuối, harness đọc khối cuối là method gốc -> RM không thấy Extract (338/440 bài).
        lines.append(f"- Extracted method name: {new_name or d.new_name}")
        frag = _extracted_lines(x, d)
        if frag:
            lines.append("- Move exactly these statements of the original method (shown as they appear in the code "
                         "to be refactored) into the new method:\n" + frag)
        lines.append(f"- Output format is unchanged: the final code block must contain the refactored original "
                     f"method `{x['methodNameBefore'].split('#')[-1].split('(')[0]}` (now calling the new method) "
                     f"followed by the new method.")
    elif t in ("Inline Method", "Move And Inline Method"):
        lines.append(f"- Inline the method into: {d.inline_into}")
        if d.target_class:
            lines.append(f"- Target class: {d.target_class}")
    return "\n".join(lines) + "\n\n"


def _extracted_lines(x: dict, d: bench.DevDecision) -> str:
    """Các dòng của method GỐC chứa câu lệnh mà developer đã extract (giao của tập câu lệnh như metrics.alignment)."""
    if not d.extracted_code:
        return ""
    from . import metrics
    src = x["sourceCodeBeforeRefactoring"]
    gold = metrics.statements(metrics._body(d.extracted_code)) & metrics.statements(metrics._body(src))
    if not gold:
        return ""
    body_lines = metrics._body(src).split("\n")
    keep = [ln for ln in body_lines if ln.strip() and (metrics.statements(ln) & gold)]
    return "\n".join(keep)


def _body_of(code: str) -> str:
    i, j = code.find("{"), code.rfind("}")
    return code[i + 1:j].strip("\n") if i >= 0 and j > i else code


def with_decision(prompt: str, block: str) -> str:
    k = prompt.rfind("Instructions:")
    return prompt[:k] + block + prompt[k:] if k >= 0 else prompt + "\n\n" + block


# --------------------------------------------------------------------------- nhánh C: LLM chỉ quyết định

DECIDE_SYSTEM = ("You are an expert Java engineer choosing where a method should live. You only make the "
                 "decision; a deterministic tool performs the edit. Answer with JSON only.")


def decide_prompt(x: dict, cands: list, k: int, want_name: bool) -> str:
    lines = [f"Refactoring: {x['type']}",
             f"Source class: {x['classNameBefore']}  (file {x['filePathBefore']})",
             "Method to move:", "```java", x["sourceCodeBeforeRefactoring"].strip(), "```",
             f"Candidate target classes (already checked: they exist and the move is mechanically feasible):"]
    lines += candidate_lines(cands, k)
    lines.append("")
    lines.append("Choose the class where this method most naturally belongs (where a developer of this project "
                 "would put it). Return JSON: {\"ranking\": [best index, second, third], "
                 + ("\"new_name\": \"<new method name in camelCase>\", " if want_name else "\"new_name\": null, ")
                 + "\"rationale\": \"<one sentence>\"}")
    return "\n".join(lines)


def cfl_feedback(stage: str, message: str) -> str:
    return (f"Your previous answer failed the {stage} check:\n{message.strip()[:2000]}\n\n"
            "Fix the problem and answer again in exactly the same output format.")


# --------------------------------------------------------------------------- Extract Method (v5): ứng viên = đoạn câu lệnh

def extract_candidate_lines(frs: list, k: int) -> list[str]:
    """Danh sách đoạn ứng viên, DÙNG CHUNG cho C (extract_decide_prompt) và Acand: hai nhánh thấy y hệt."""
    out = []
    for i, f in enumerate(frs[:k]):
        ps = ", ".join(f"{ty} {nm}" for ty, nm in f.params) or "none"
        ret = ("returns the method's result" if f.tail_return else
               f"returns {f.out[1]}" if f.out else "returns nothing")
        out.append(f"[{i}] lines {f.line_from}-{f.line_to} of the method ({f.n_stmts} statement(s); "
                   f"parameters: {ps}; {ret}):")
        out.append("```java\n" + f.text.rstrip() + "\n```")
    return out


def extract_candidates_block(frs: list, k: int) -> str:
    return ("Candidate fragments to extract (already checked: each is a contiguous block of statements that can be "
            "mechanically extracted into a new method):\n" + "\n".join(extract_candidate_lines(frs, k)) + "\n\n")


def extract_choice_block(f, name: str | None) -> str:
    """Đường dự phòng của C: quyết định của LLM (đoạn + tên) đưa cho LLM tự viết mã (không dùng đáp án developer)."""
    lines = ["Refactoring decision (already made, follow it exactly):"]
    if name:
        lines.append(f"- Extracted method name: {name}")
    lines.append("- Move exactly these statements of the original method into the new method:\n" + f.text.rstrip())
    lines.append("- Output format is unchanged: the final code block must contain the refactored original method "
                 "(now calling the new method) followed by the new method.")
    return "\n".join(lines) + "\n\n"


def extract_decide_prompt(x: dict, frs: list, k: int) -> str:
    src = x["sourceCodeBeforeRefactoring"].strip()
    numbered = "\n".join(f"{i + 1:4d}| {ln}" for i, ln in enumerate(src.split("\n")))
    lines = ["Refactoring: Extract Method",
             f"Class: {x['classNameBefore']}  (file {x['filePathBefore']})",
             "Method to refactor (with line numbers):", "```java", numbered, "```",
             "Candidate fragments to extract (already checked: each is a contiguous block of statements that can be "
             "mechanically extracted into a new method):"]
    lines += extract_candidate_lines(frs, k)
    lines.append("")
    lines.append("Choose the fragment a developer of this project would most naturally extract into its own method, "
                 "and name the new method. Return JSON: {\"ranking\": [best index, second, third], "
                 "\"new_name\": \"<new method name in camelCase>\", \"rationale\": \"<one sentence>\"}")
    return "\n".join(lines)


EXTRACT_DECIDE_SYSTEM = ("You are an expert Java engineer deciding which code fragment to extract into a new method. "
                         "You only make the decision; a deterministic tool performs the edit. Answer with JSON only.")
