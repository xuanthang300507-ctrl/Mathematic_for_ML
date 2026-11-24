"""Matrix multiplication by explicit scalar row-column sums."""

import numpy as np
from numpy.typing import NDArray


def matrix_multiply(
    A: NDArray[np.generic], B: NDArray[np.generic]
) -> NDArray[np.generic]:
#để  thực hiện phép nhân ma trận C = A * B mà không làm thay đổi bất kỳ đầu vào nào, 
#hàm này nhận hai mảng hai chiều A và B có hình dạng (m, n) và (n, p) tương ứng, 
#và trả về một mảng mới C có hình dạng (m, p). 
    """Return C[i, j] = sum(A[i, k] * B[k, j]) without conjugation.

    Parameters
    ----------
    A, B : numpy.ndarray
        Nonempty 2-D arrays of shapes (m, n) and (n, p). Signed/unsigned
        integer, floating-point, and complex dtypes are supported.
        No implicit conversion from other input representations.

    Returns
    -------
    numpy.ndarray
        A newly allocated array of shape (m, p), including shape (1, 1),
        with dtype np.result_type(A.dtype, B.dtype). It shares no memory
        with either input. Both inputs are preserved, including on error.

    Raises
    ------
    TypeError
        If an input is not an ndarray, has an unsupported dtype, or both
        inputs are integer arrays whose common dtype is floating-point.
    ValueError
        If an input is not 2-D, has an empty axis, or inner sizes differ.
    OverflowError
        If a completed integer output entry does not fit the result dtype.
        Integer products and partial sums may exceed that dtype's bounds.

    Warns
    -----
    RuntimeWarning
        When NumPy reports floating-point overflow, invalid arithmetic,
        or underflow. Nonfinite values propagate and are not rejected.
        A warning for every underflow is not guaranteed.

    Notes
    -----
    F04-D01 through F04-D06 were approved on 2026-11-24 and are recorded
    in PROMPT_LOG.md. Integer products and sums use Python int; bounds
    are checked only after each complete output entry. Other scalars
    and the accumulator use the common dtype. Products and additions
    are separate operations, with k increasing from 0 through n - 1.
    Integer-to-float/complex conversion can lose precision. No wider
    accumulator, reordering, compensation, or conjugation is used.

    NumPy warning modes are set locally to warn and restored on exit.
    Zero products are evaluated even with NaN/infinity. No warnings or
    nonfinite results are silently removed or repaired.

    Under unit-cost scalar arithmetic, time is O(m * n * p), output
    storage is O(m * p), and there are O(1) scalar temporaries. A Python
    integer accumulator can require O(b + log(n)) bits for b-bit inputs;
    its bit-operation costs are not assumed constant.
    """
    for operand in (A, B):
        if not isinstance(operand, np.ndarray):
            raise TypeError("Each operand must be a NumPy ndarray.")
        #nếu một trong các toán hạng không phải là một mảng NumPy, 
        #ném ra TypeError với thông báo "Mỗi toán hạng phải là một ndarray của NumPy."
        if operand.ndim != 2:
            raise ValueError("Each operand must be two-dimensional.")
        #nếu một trong các toán hạng không phải là một mảng hai chiều, 
        #ném ra ValueError với thông báo "Mỗi toán hạng phải có hai chiều
        if operand.dtype.kind not in "iufc":
            raise TypeError("Each operand must have a numeric dtype.")
        #nếu loại dữ liệu của một trong các toán hạng không phải là số nguyên, số thực hoặc số phức, 
        #ném ra TypeError với thông báo "Mỗi toán hạng phải có một dtype số."
        if operand.shape[0] == 0 or operand.shape[1] == 0:
            raise ValueError("Each operand must have positive dimensions.")
        #nếu bất kỳ chiều nào của một trong các toán hạng bằng 0, 
        #ném ra ValueError với thông báo "Mỗi toán hạng phải có các chiều dương."

    rows, inner_size = A.shape
    if inner_size != B.shape[0]:
        raise ValueError("The inner dimensions must match.")
    #nếu kích thước bên trong của A không bằng số hàng của B,
    #ném ra ValueError với thông báo "Các kích thước bên trong phải khớp nhau."
    columns = B.shape[1]
    result_dtype = np.result_type(A.dtype, B.dtype)
    both_integer = A.dtype.kind in "iu" and B.dtype.kind in "iu"
    if both_integer and result_dtype.kind not in "iu":
        raise TypeError("Integer operands require an integer result dtype.")
    #nếu cả hai toán hạng đều là số nguyên nhưng loại dữ liệu kết quả không phải là số nguyên, 
    #ném ra TypeError với thông báo "Các toán hạng số nguyên yêu cầu một dtype kết quả số nguyên."

    result = np.empty((rows, columns), dtype=result_dtype)
    if result_dtype.kind in "iu":
        limits = np.iinfo(result_dtype)
        for row_index in range(rows):
            for column_index in range(columns):
                accumulator = 0
                for k in range(inner_size):
                    product = int(A[row_index, k]) * int(B[k, column_index])
                    accumulator = accumulator + product
                if accumulator < limits.min or accumulator > limits.max:
                    raise OverflowError("Integer result exceeds dtype.")
                result[row_index, column_index] = accumulator
    #nếu loại dữ liệu kết quả là số nguyên, thực hiện phép nhân từng phần tử bằng cách chuyển đổi 
    #các phần tử của A và B sang int, tính tích và cộng dồn vào biến tích lũy. 
    # Sau khi hoàn tất, kiểm tra xem giá trị tích lũy có nằm trong giới hạn của loại dữ liệu kết quả hay không.
    # Nếu vượt quá giới hạn, ném ra OverflowError với thông báo "Kết quả số nguyên vượt quá dtype." 
    # Nếu không, gán giá trị tích lũy vào mảng kết quả.
    else:
        with np.errstate(over="warn", invalid="warn", under="warn"):
            for row_index in range(rows):
                for column_index in range(columns):
                    accumulator = result_dtype.type(0)
                    for k in range(inner_size):
                        left = result_dtype.type(A[row_index, k])
                        right = result_dtype.type(B[k, column_index])
                        product = left * right
                        accumulator = accumulator + product
                    result[row_index, column_index] = accumulator
    #nếu loại dữ liệu kết quả không phải là số nguyên, sử dụng np.errstate để cảnh báo khi
    #tràn, phép toán không hợp lệ hoặc tràn dưới xảy ra. Thực hiện phép nhân từng phần tử 
    #bằng cách chuyển đổi các phần tử của A và B sang loại dữ liệu kết quả trước khi 
    #nhân và cộng dồn vào biến tích lũy.

    return result
