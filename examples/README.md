# Examples

Three small tutorial functions that show how a plugin function takes Excel cells
and returns a result. They flatten a table, calculate a weighted error, and
filter a table's rows.

In UDF Call, pick a function under **My plugins**, such as
`examples.tutorial_flatten`. In your project's own code, import it:

```python
from plugins.examples import tutorial_flatten
```

## Functions

### `tutorial_flatten(x)`

Rearranges the cells of a table into one column, row by row.

- `x`: a range of cells, or a single cell.
- Result: the cells as a one-dimensional array. A single cell's value is
  returned unchanged.

### `tutorial_weighted_rmse(prediction, truth, weights=None)`

Calculates the weighted root mean square error,
`sqrt(sum(w * (prediction - truth)^2) / sum(w))`.

- `prediction`: the predicted values.
- `truth`: the true values.
- `weights`: optional. The weight `w` of each value; the weights need not sum
  to 1. Without them, every value counts equally.
- Result: one number. The function raises an error if the arrays given do not
  all have the same shape.

### `tutorial_filter_by_substring(table, column_name, text)`

Keeps the rows of a table whose cell in one column contains a text.

- `table`: the table, with its column names in the first row.
- `column_name`: the column to search. A header that is a number is matched by
  its string form, such as `2024.0`.
- `text`: the text to look for. Upper and lower case differ, and characters
  such as `.` and `*` have no special meaning.
- Result: the matching rows, under the table's column names. Blank cells
  never match. Search a column of text: a column of numbers may be compared as
  text, such as `15.0`, or raise an error, depending on the table's other
  cells.

## Function left out

Finplicity's UDF tutorial has a fourth function, `tutorial_read_pdf`, which
extracts the text of a PDF file. It is not in this plugin because it opens a
file at any path it is given, and catalog plugins do not access files.
