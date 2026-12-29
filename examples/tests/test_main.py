import numpy as np
import pytest

from main import tutorial_filter_by_substring, tutorial_flatten, tutorial_weighted_rmse


def test_flatten_lists_the_cells_row_by_row():
    table = np.array([[1.0, 2.0], [3.0, 4.0]])

    assert tutorial_flatten(table).tolist() == [1.0, 2.0, 3.0, 4.0]


def test_flatten_returns_a_single_value_as_is():
    value = "text"

    assert tutorial_flatten(value) is value


def test_rmse_without_weights_counts_every_error_equally():
    prediction = np.array([1.0, 7.0])
    truth = np.array([0.0, 0.0])

    # sqrt((1 + 49) / 2)
    assert tutorial_weighted_rmse(prediction, truth) == pytest.approx(5.0)


def test_rmse_divides_by_the_sum_of_the_weights():
    prediction = np.array([5.0, 1.0])
    truth = np.array([0.0, 0.0])
    weights = np.array([1.0, 2.0])

    # sqrt((1 * 25 + 2 * 1) / (1 + 2))
    assert tutorial_weighted_rmse(prediction, truth, weights) == pytest.approx(3.0)


# In the next two tests, numpy would stretch the one-value array to fit the others,
# so only the function's own shape check raises the error.
def test_rmse_rejects_truth_of_another_shape():
    with pytest.raises(ValueError):
        tutorial_weighted_rmse(np.array([1.0, 2.0]), np.array([1.0]), np.array([1.0, 1.0]))


def test_rmse_rejects_weights_of_another_shape():
    with pytest.raises(ValueError):
        tutorial_weighted_rmse(np.array([1.0, 2.0]), np.array([1.0, 1.0]), np.array([1.0]))


def test_filter_keeps_the_rows_whose_column_contains_the_text():
    table = np.array(
        [["City", "Country"], ["London", "England"], ["Paris", "France"], ["Leeds", "England"]],
        dtype=object,
    )

    result = tutorial_filter_by_substring(table, "Country", "Eng")

    assert result.to_dict("records") == [
        {"City": "London", "Country": "England"},
        {"City": "Leeds", "Country": "England"},
    ]


def test_filter_reads_the_text_literally():
    table = np.array([["Code"], ["a.c"], ["abc"]], dtype=object)

    result = tutorial_filter_by_substring(table, "Code", "a.c")

    assert result["Code"].tolist() == ["a.c"]


def test_filter_skips_blank_cells():
    table = np.array([["City"], ["London"], [None]], dtype=object)

    # "on" is also in "None", the string form of a blank cell.
    result = tutorial_filter_by_substring(table, "City", "on")

    assert result["City"].tolist() == ["London"]


def test_filter_searches_numbers_by_their_string_form():
    table = np.array([["Size"], [15.0], [2.0], [None]], dtype=object)

    result = tutorial_filter_by_substring(table, "Size", "15")

    assert result["Size"].tolist() == [15.0]


def test_filter_searches_numbers_beside_text():
    table = np.array([["Size"], [15.0], ["a15"], ["b"]], dtype=object)

    result = tutorial_filter_by_substring(table, "Size", "15")

    assert result["Size"].tolist() == [15.0, "a15"]


def test_filter_keeps_the_column_names_of_a_table_without_rows():
    table = np.array([["City", "Country"]], dtype=object)

    result = tutorial_filter_by_substring(table, "City", "on")

    assert result.columns.tolist() == ["City", "Country"]


def test_filter_finds_a_number_header_by_its_string_form():
    table = np.array([["City", 2024.0], ["London", "up"], ["Paris", "down"]], dtype=object)

    result = tutorial_filter_by_substring(table, "2024.0", "up")

    assert result["City"].tolist() == ["London"]
