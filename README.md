# Mathematic_for_ML

Bài tập Phương pháp toán cho Máy học bằng Python, quy trình tại `flow/`.
Chương 6 đã có mã, đặc tả, kiểm thử và báo cáo tại
[`chapters/ch6_estimation/README.md`](chapters/ch6_estimation/README.md).
Chương 5 đã có các thuật toán tối ưu; chương 6 tái sử dụng trực tiếp
`chapters/ch5_optimization/optim/descent.py` cho ước lượng số.
Chương 6 dùng lại nghịch đảo Gauss–Jordan của chương 1 qua adapter `inverse_gj`.
Gradient OLS dùng lại chương 3: chia gradient SSE cho `n` để trả gradient MSE.

Python >=3.10. Từ thư mục gốc:

```powershell
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
.venv/Scripts/python.exe -m pytest -v
```

Nếu dùng uv: `uv venv --python 3.12 .venv`, sau đó
`uv pip install --python .venv/Scripts/python.exe -r requirements.txt`.
Thí nghiệm: `.venv/Scripts/python.exe -m chapters.ch6_estimation.experiments`.
Prompt log sẽ tổng hợp khi người dùng yêu cầu; chứng cứ gốc được giữ trong chương.
