"""ST1 · Adapter: MoveFlow (sản phẩm capstone của nhóm) sau 6 module cùng tên, cùng chữ ký với product/.

Phần bọc code thật của MoveFlow: voice, receipt, act. Phần dùng lại product/: knowledge, memory, decide.
MoveFlow là repo private nên không chép code vào đây; chỉ import từ thư mục trong biến môi trường MOVEFLOW_ROOT.
"""
import os
import sys
from pathlib import Path

_root = os.environ.get("MOVEFLOW_ROOT", "")
if not (Path(_root) / "src" / "agents" / "furniture_correction.py").is_file():
    raise RuntimeError("Đặt MOVEFLOW_ROOT trỏ tới bản checkout của MoveFlow (xem submission/STRETCH.md)")
if _root not in sys.path:
    sys.path.append(_root)
