from typing import Any, Optional

import numpy as np
import pandas as pd


# Example 1: Flatten a table (rearrange the cells into a column)
#   * Common data types include
#     * a blank cell -> None;
#     * a cell of number -> float; text -> str; Boolean -> bool; datetime -> datetime.datetime;
#     * multiple cells -> numpy.ndarray.
#   * In this example, if the input has multiple cells, i.e., it is a numpy.ndarray object, use
#     numpy.ndarray.flatten() to flatten the input data, otherwise return the input as is.
def tutorial_flatten(x: Any) -> Any:
    """Flatten a table (rearrange the cells into a column).

    Args:
        x (Any): The input data. See common data types to understand its possible types.

    Returns:
        Any: The flattened input data. See common data types to understand its possible types.
    """
    return x.flatten() if isinstance(x, np.ndarray) else x


# Example 2: Calculate the weighted root mean square error (RMSE) using numpy
#   * When running UDFs, the default value of an optional argument will be used if its
#     input location is not provided.
#   * Raise an exception with your own message to tell the user what is wrong with the input.
#   * numpy.float64 is also an acceptable type for output. Feel free to use numpy.
def tutorial_weighted_rmse(
    prediction: np.ndarray, truth: np.ndarray, weights: Optional[np.ndarray] = None
) -> np.float64:
    """Calculate the weighted RMSE using numpy.

    Args:
        prediction (numpy.ndarray): The prediction values.
        truth (numpy.ndarray): The truth values.
        weights (numpy.ndarray | None): The weights (optional). Must match ``prediction`` shape;
            need not sum to 1 (normalization uses ``sum(weights)``).

    Returns:
        numpy.float64: The RMSE, ``sqrt(sum(w_i * e_i^2) / sum(w_i))`` with ``e = prediction - truth``.
    """
    if weights is None:
        weights = np.ones_like(truth)
    if not prediction.shape == truth.shape == weights.shape:
        raise ValueError("Array shapes do not match.")
    err = (prediction - truth) ** 2
    return np.sqrt(np.sum(weights * err) / np.sum(weights))


# Example 3: Filter a table by substring using pandas
#   * pandas.DataFrame is also an acceptable type for output. Feel free to use pandas.
#   * A column can mix text, numbers and blank cells, so compare the string form of each cell.
def tutorial_filter_by_substring(table: np.ndarray, column_name: str, text: str) -> pd.DataFrame:
    """Filter a table by substring using pandas.

    Args:
        table (numpy.ndarray): The table.
        column_name (str): The column name (must match the string form of the header cell).
        text (str): The text. A number is searched by its string form, such as ``15.0``.

    Returns:
        pandas.DataFrame: The rows containing the text at the given column. Blank cells never match.
    """
    header = [str(c) for c in table[0, :]]
    df = pd.DataFrame(data=table[1:, :], columns=header)
    matches = [cell is not None and str(text) in str(cell) for cell in df[str(column_name)]]
    return df.loc[matches]
