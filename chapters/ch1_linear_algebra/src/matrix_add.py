"""Matrix addition by scalar loops with explicit dtype and overflow rules."""

import numpy as np
from numpy.typing import NDArray


def matrix_add(
    A: NDArray[np.generic], B: NDArray[np.generic]
) -> NDArray[np.generic]:
#để thực hiện phép cộng ma trận C = A + B mà không làm thay đổi bất kỳ đầu vào nào, 
#hàm này nhận hai mảng hai chiều A và B có cùng hình dạng dương (m, n) và 
#trả về một mảng mới C có cùng hình dạng. 
    """Return C[i, j] = A[i, j] + B[i, j] without modifying either input.

    Parameters
    ----------
    A, B : numpy.ndarray
        Two-dimensional arrays with the same positive shape (m, n).
        Signed/unsigned integer, floating-point, and complex dtypes
        are supported. No implicit input conversion or broadcasting.

    Returns
    -------
    numpy.ndarray
        A newly allocated array of shape (m, n), with dtype determined
        by np.result_type(A.dtype, B.dtype). It shares no memory with
        either input. A and B may alias each other or be read-only views.

    Raises
    ------
    TypeError
        If either input is not an ndarray, has an unsupported dtype,
        or both inputs are integer arrays whose common dtype is floating.
    ValueError
        If either array is not 2-D, has an empty axis, or shapes differ.
    OverflowError
        If an exact integer sum is outside the result dtype's bounds.
        Both inputs remain unchanged, including on this error path.

    Warns
    -----
    RuntimeWarning
        For floating-point overflow or invalid arithmetic. NaN/infinity
        propagate according to the common dtype; they are not rejected.

    Notes
    -----
    Implements F03 decisions D01-D06 approved on 2026-11-24 and recorded
    in the project PROMPT_LOG.md. Integer sums use Python int before
    bounds checks. Other scalar operands are converted to the common
    dtype before addition, without deliberately increasing precision.
    Large integers mixed with float/complex can lose precision during
    conversion; ordinary floating-point rounding is accepted.

    NumPy overflow/invalid modes are locally set to warn and restored
    on exit. Warnings are not silenced and result values are not repaired.
    For a fixed dtype, time and output storage are O(m * n), and
    auxiliary storage excluding the output is O(1).
    """
    for operand in (A, B): 
        if not isinstance(operand, np.ndarray):
            raise TypeError("Each operand must be a NumPy ndarray.")
        #nếu operand không phải là một mảng numpy, ném ra TypeError với thông báo "Mỗi toán hạng phải là một ndarray của NumPy."
        if operand.ndim != 2:
            raise ValueError("Each operand must be two-dimensional.")
        #nếu operand không phải là một mảng hai chiều, ném ra ValueError với thông báo "Mỗi toán hạng phải có hai chiều."
        if operand.dtype.kind not in "iufc":
            raise TypeError("Each operand must have a numeric dtype.")
        #nếu loại dữ liệu của operand không phải là số nguyên, số thực hoặc số phức, ném ra TypeError với thông báo "Mỗi toán hạng phải có một dtype số."
        if operand.shape[0] == 0 or operand.shape[1] == 0:
            raise ValueError("Each operand must have positive dimensions.")
        #nếu bất kỳ chiều nào của operand bằng 0, ném ra ValueError với thông báo "Mỗi toán hạng phải có các chiều dương."


    if A.shape != B.shape:
        raise ValueError("Operands must have exactly the same shape.")
    #nếu hình dạng của A và B không giống nhau, 
    #ném ra ValueError với thông báo "Các toán hạng phải có cùng hình dạng chính xác."

    result_dtype = np.result_type(A.dtype, B.dtype)
    both_integer = A.dtype.kind in "iu" and B.dtype.kind in "iu"
    if both_integer and result_dtype.kind not in "iu":
        raise TypeError("Integer operands require an integer result dtype.")
    #nếu cả hai toán hạng đều là số nguyên nhưng loại dữ liệu kết quả không phải là số nguyên, 
    #ném ra TypeError với thông báo "Các toán hạng số nguyên yêu cầu một dtype kết quả số nguyên."
    

    rows, columns = A.shape
    result = np.empty((rows, columns), dtype=result_dtype)
    if result_dtype.kind in "iu":
        limits = np.iinfo(result_dtype)
        for row_index in range(rows):
            for column_index in range(columns):
                total = int(A[row_index, column_index]) + int(
                    B[row_index, column_index]
                )
                if total < limits.min or total > limits.max:
                    raise OverflowError("Integer sum exceeds result dtype.")
                result[row_index, column_index] = total
    #nếu loại dữ liệu kết quả là số nguyên, thực hiện phép cộng từng phần tử bằng cách chuyển đổi 
    #các phần tử của A và B sang int, kiểm tra xem tổng có nằm trong giới hạn của 
    #loại dữ liệu kết quả hay không. Nếu vượt quá giới hạn, ném ra OverflowError với 
    #thông báo "Tổng số nguyên vượt quá dtype kết quả." Nếu không, gán tổng vào mảng kết quả.
    else:
        with np.errstate(over="warn", invalid="warn"):
            for row_index in range(rows):
                for column_index in range(columns):
                    left = result_dtype.type(A[row_index, column_index])
                    right = result_dtype.type(B[row_index, column_index])
                    result[row_index, column_index] = left + right
    #nếu loại dữ liệu kết quả không phải là số nguyên, sử dụng np.errstate để cảnh báo khi 
    #tràn hoặc phép toán không hợp lệ xảy ra. Thực hiện phép cộng từng phần tử bằng cách chuyển đổi 
    #các phần tử của A và B sang loại dữ liệu kết quả trước khi cộng và gán tổng vào mảng kết quả.

    return result
