"""Conjugate transpose by explicit indexing and scalar conjugation."""

import numpy as np
from numpy.typing import NDArray


def matrix_conjugate_transpose(
    A: NDArray[np.generic],
) -> NDArray[np.generic]:
#để thực hiện phép chuyển vị liên hợp ma trận B = A^H mà không làm thay đổi bất kỳ đầu vào nào,
#sử dụng lập chỉ mục tường minh và phép liên hợp vô hướng. 
#Hàm nhận một mảng hai chiều A và trả về một mảng mới B với B[j, i] = conjugate(A[i, j]). 
    """Return B with B[j, i] = conjugate(A[i, j]).

    Parameters
    ----------
    A : numpy.ndarray
        Two-dimensional array of shape (m, n), with m, n >= 1.
        Signed/unsigned integer, floating-point, and complex dtypes
        are supported. NaN and infinity are accepted. Special ndarray
        subclass mask/metadata semantics are outside this contract.

    Returns
    -------
    numpy.ndarray
        A newly allocated array of shape (n, m), with the same dtype.
        Complex entries retain their real component and negate their
        imaginary component; real entries retain their values. The
        result shares no memory with A, and A is left unchanged.

    Raises
    ------
    TypeError
        If A is not an ndarray or has an unsupported dtype, including
        boolean, string, object, datetime, and timedelta dtypes.
    ValueError
        If A is not two-dimensional or either dimension is zero.

    Notes
    -----
    Implements the F02-specific contract approved on 2026-11-24
    (spec.md, section 8.1). No implicit input conversion is performed.
    Error text and precedence for simultaneous violations are unspecified.
    Scalar conjugation also handles NaN/infinity component by component.
    No matrix transpose or whole-array conjugation is used internally.

    For a fixed dtype, time and output storage are O(m * n), and
    auxiliary storage excluding the output is O(1).
    """
    if not isinstance(A, np.ndarray):
        raise TypeError("A must be a NumPy ndarray.")
    #nếu A không phải là một mảng NumPy, ném ra TypeError với thông báo "A phải là một ndarray của NumPy."

    if A.ndim != 2:
        raise ValueError("A must be two-dimensional.")
    #nếu A không phải là một mảng hai chiều, ném ra ValueError với thông báo "A phải có hai chiều."

    if A.dtype.kind not in "iufc":
        raise TypeError("A must have an integer, real, or complex dtype.")
    #nếu loại dữ liệu của A không phải là số nguyên, số thực hoặc số phức, ném ra TypeError với thông báo "A phải có một dtype số."

    rows, columns = A.shape
    if rows == 0 or columns == 0:
        raise ValueError("A must have positive row and column dimensions.")
    #nếu bất kỳ chiều nào của A bằng 0, ném ra ValueError với thông báo "A phải có các chiều hàng và cột dương."

    result = np.empty((columns, rows), dtype=A.dtype)
    for row_index in range(rows):
        for column_index in range(columns):
            value = A[row_index, column_index]
            result[column_index, row_index] = value.conjugate()
    #nếu loại dữ liệu của A là số nguyên, thực hiện phép chuyển vị liên hợp bằng cách lấy từng phần tử của A,
    #lấy liên hợp của nó (giữ nguyên phần thực và đảo dấu phần ảo), 
    #và gán giá trị liên hợp vào vị trí tương ứng trong mảng kết quả

    return result
