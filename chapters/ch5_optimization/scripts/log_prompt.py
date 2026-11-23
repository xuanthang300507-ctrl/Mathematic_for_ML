"""Thêm 1 mục vào docs/PROMPT_LOG.md theo đúng định dạng (ID tự tăng).

Ví dụ:
  python scripts/log_prompt.py --tool "Claude" --goal "Viết convexity.py" \
      --prompt "Viết hàm check_by_hessian ..." --outcome "Chạy đúng 10/10 hàm" \
      --files optim/convexity.py --verify "pytest tests/test_convexity.py" --status OK

Có thể bỏ trống tham số để nhập tương tác (--interactive).
"""
import argparse
import re
import time
from pathlib import Path

LOG = Path(__file__).resolve().parent.parent / "docs" / "PROMPT_LOG.md"


def next_id(text: str) -> int:
    ids = [int(m) for m in re.findall(r"^### P-(\d+)", text, flags=re.M)]
    return max(ids, default=0) + 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for k in ("tool", "goal", "prompt", "outcome", "files", "verify", "status", "issues"):
        ap.add_argument(f"--{k}", default=None)
    ap.add_argument("--interactive", action="store_true")
    a = ap.parse_args()
    d = vars(a)
    if a.interactive:
        for k in ("tool", "goal", "prompt", "outcome", "files", "verify", "status", "issues"):
            d[k] = input(f"{k}: ") or d[k]
    text = LOG.read_text(encoding="utf-8") if LOG.exists() else ""
    entry = f"""
### P-{next_id(text):03d} | {time.strftime('%Y-%m-%d %H:%M')} | {d['tool'] or '?'} | {d['status'] or 'TODO'}
- **Mục tiêu:** {d['goal'] or ''}
- **Prompt:**
  ```text
  {(d['prompt'] or '').replace(chr(10), chr(10) + '  ')}
  ```
- **Kết quả:** {d['outcome'] or ''}
- **File thay đổi:** {d['files'] or ''}
- **Cách kiểm chứng:** {d['verify'] or ''}
- **Vấn đề / chỉnh sửa tay:** {d['issues'] or 'không'}
"""
    LOG.write_text(text.rstrip() + "\n" + entry, encoding="utf-8")
    print(f"Đã ghi P-{next_id(text):03d} vào {LOG}")


if __name__ == "__main__":
    main()
