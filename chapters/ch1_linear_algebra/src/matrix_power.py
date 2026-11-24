"""Nonnegative integer matrix powers by repeated manual multiplication."""

import numpy as np
from numpy.typing import NDArray

from .matrix_multiply import matrix_multiply


def matrix_power(
    A: NDArray[np.generic], k: int | np.integer
) -> NDArray[np.generic]:
#để thực hiện phép lũy thừa ma trận A**k mà không làm thay đổi bất kỳ đầu vào nào,
#trong đó A là một mảng 2-D vuông không rỗng với dtype số nguyên, thực hoặc phức, 
#và k là một số nguyên vô hướng không âm.
    """Return A**k by left-associated calls to the F04 implementation.

    Parameters
    ----------
    A : numpy.ndarray
        Nonempty square 2-D array with signed/unsigned integer,
        floating-point, or complex dtype. No implicit list/tuple conversion.
    k : int or numpy.integer
        Nonnegative scalar integer. Boolean values, all floating-point
        values (including 1.0), and 0-D arrays are not exponent scalars.

    Returns
    -------
    numpy.ndarray
        Independent array of the same shape as A, with dtype
        np.result_type(A.dtype, A.dtype), possibly native byte order.
        k=0 returns identity, even for zero/singular/nonfinite A.
        k=1 returns a copy without multiplication. For k>=2, repeated
        R=matrix_multiply(R,A) is used exactly k-1 times. A is preserved.

    Raises
    ------
    TypeError
        For an unsupported input representation, matrix dtype, or exponent
        type, including bool, numpy.bool_, float, or ndarray exponents.
    ValueError
        For a matrix that is not 2-D/nonempty/square, or a negative k.
        No inverse algorithm is called for negative exponents.
    OverflowError
        Propagated from F04 when an integer intermediate matrix power
        cannot be stored in the result dtype. This can happen even if
        the final exact mathematical power would fit that dtype.

    Warns
    -----
    RuntimeWarning
        Propagated from F04 for floating-point arithmetic events. NaN and
        infinity propagate for k>=2; underflow warnings are not guaranteed.

    Notes
    -----
    F05-D01 through F05-D06 were approved on 2026-11-24 (PROMPT_LOG.md).
    Integer products/partial sums inside F04 are exact Python integers,
    but every completed intermediate matrix must fit the chosen dtype.
    Float/complex operations retain F04's increasing-index accumulation;
    no higher precision, regrouping, compensation, or result repair is used.
    No library power, matrix product, or inverse implements this function.

    For a d-by-d matrix and k>=2, there are k-1 matrix multiplications,
    O((k-1)*d**3) unit-cost scalar operations. k=0/1 takes O(d**2) time.
    Output storage and additional matrix working storage are O(d**2).
    Python integer bit-operation costs inside F04 are not constant.
    """
    if not isinstance(A, np.ndarray):
        raise TypeError("A must be a NumPy ndarray.")
    #nếu A không phải là một mảng NumPy, ném ra TypeError với thông báo "A phải là một ndarray của NumPy."
    if A.ndim != 2:
        raise ValueError("A must be two-dimensional.")
    #nếu A không phải là một mảng hai chiều, ném ra ValueError với thông báo "A phải có hai chiều."
    if A.dtype.kind not in "iufc":
        raise TypeError("A must have an integer, real, or complex dtype.")
    #nếu loại dữ liệu của A không phải là số nguyên, số thực hoặc số phức, 
    #ném ra TypeError với thông báo "A phải có một dtype số nguyên, thực hoặc phức."
    rows, columns = A.shape
    if rows == 0 or columns == 0 or rows != columns:
        raise ValueError("A must be nonempty and square.")
    #nếu A có bất kỳ chiều nào bằng 0 hoặc không phải là ma trận vuông, 
    #ném ra ValueError với thông báo "A phải là không rỗng và

    if isinstance(k, (bool, np.bool_)) or not isinstance(k, (int, np.integer)):
        raise TypeError("k must be a non-boolean scalar integer.")
    #nếu k là một giá trị boolean hoặc không phải là một số nguyên vô hướng,
    #ném ra TypeError với thông báo "k phải là một số nguyên vô hướng không boolean."
    exponent = int(k)
    if exponent < 0:
        raise ValueError("Negative exponents are not supported.")
    #nếu k là một số nguyên âm, ném ra ValueError với thông báo "Không hỗ trợ số mũ âm."

    result_dtype = np.result_type(A.dtype, A.dtype)
    if exponent == 0:
        result = np.zeros((rows, rows), dtype=result_dtype)
        for index in range(rows):
            result[index, index] = 1
        return result
    #nếu k bằng 0, tạo một ma trận đơn vị có cùng kích thước với A và trả về nó.

    result = A.astype(result_dtype, copy=True)
    for _ in range(exponent - 1):
    #để thực hiện phép lũy thừa ma trận A**k mà không làm thay đổi bất kỳ đầu vào nào, 
    #dùng một vòng lặp để nhân ma trận A với chính nó k-1 lần, sử dụng hàm matrix_multiply.
        result = matrix_multiply(result, A)
    return result

