"""Ordinary matrix transpose using explicit mathematical index mapping."""

import numpy as np
from numpy.typing import NDArray 
#NDArray là một kiểu dữ liệu trong numpy.typing
#để chỉ định rằng một biến là một mảng numpy (numpy array)


def matrix_transpose(A: NDArray[np.generic]) -> NDArray[np.generic]:
#để thực hiện phép chuyển vị ma trận A.T mà không làm thay đổi bất kỳ đầu vào nào,
#trong đó A là một mảng 2-D không rỗng với dtype số nguyên, thực hoặc phức. 
    """Return the ordinary transpose of a real or complex matrix.

    Parameters
    ----------
    A : numpy.ndarray
        Two-dimensional array of shape (m, n), with m >= 1 and n >= 1.
        Signed integer, unsigned integer, floating-point, and complex
        dtypes are supported. NaN and infinity values are preserved.

    Returns
    -------
    numpy.ndarray
        A newly allocated array of shape (n, m), with the same dtype as A.
        Each element satisfies result[j, i] = A[i, j]. Complex values
        are copied without conjugation. The result shares no memory
        with A, and A is left unchanged.

    Raises
    ------
    TypeError
        If A is not a NumPy ndarray or its dtype is unsupported, including
        boolean, string, object, datetime, and timedelta dtypes.
    ValueError
        If A is not two-dimensional or either dimension is zero.

    Notes
    -----
    This first iteration follows the function-specific interface approved
    for P01. NaN and infinity are copied without a separate finiteness
    check. The algorithm performs element assignments only.

    Time complexity is O(m * n). Output storage is O(m * n), and
    auxiliary space excluding the output is O(1), for a fixed dtype.
    """
    if not isinstance(A, np.ndarray):
        raise TypeError("A must be a NumPy ndarray.")
    #nếu A không phải là mảng numpy, raise TypeError với thông báo 

    if A.ndim != 2:
        raise ValueError("A must be two-dimensional.")
    #ndim là số chiều của mảng
    #nếu A không phải là mảng 2D, raise ValueError với thông báo

    if A.dtype.kind not in "iufc":
    #i, u, f, c là các loại dữ liệu được hỗ trợ: integer, unsigned integer, floating-point, complex
        raise TypeError(
            "A must have an integer, floating-point, or complex dtype."
        )
        #nếu A không có dtype được hỗ trợ, raise TypeError với thông báo
    rows, columns = A.shape
    if rows == 0 or columns == 0:
        raise ValueError("A must have positive row and column dimensions.")
    #nếu số hàng hoặc số cột của A bằng 0, raise ValueError với thông báo

    result = np.empty((columns, rows), dtype=A.dtype)
    #np.empty cấp phát vùng nhớ nhưng không tự điền số 0
    #giả sử A có shape (m, n), thì result sẽ có shape (n, m) và cùng dtype với A
    for row_index in range(rows):
    #duyệt qua từng hàng của mảng A
        for column_index in range(columns):
        #duyệt qua từng cột của mảng A
            result[column_index, row_index] = A[row_index, column_index]
            #gán giá trị của nó vào vị trí đã hoán đổi trong mảng result

    return result

