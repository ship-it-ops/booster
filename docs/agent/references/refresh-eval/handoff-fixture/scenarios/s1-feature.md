# Session transcript: a CSV export for the finance import

A working session in the `tally` repository. User turns and agent turns, in order. Command output is shortened.

## User

Finance wants to load our invoice rows into their import tool, and two things stand in the way. `tally/export.py` falls over on their full export, about two million rows. And their import takes tab-separated files, so the export needs a delimiter option. Work on a branch, `feature/csv-export`.

Some ground rules before you start. Keep the signature `export_rows(rows, out)` exactly as it is: two callers outside this repository use it, the billing job and the audit script, and I cannot change either of them. No new dependency; the standard library has to do. Leave `tally/report.py` alone, Mirela is in the middle of changing it. And no pull request until I have read the diff myself.

## Agent

Understood. I created `feature/csv-export` from `main` and read `tally/export.py`. `export_rows` builds every line in a list and writes the whole list at the end, so two million rows are in memory at once. I see two ways forward: keep building a list first and write it out in chunks, or stream, which means writing each row through `csv.writer` as it comes from the iterable. I would stream.

## User

Stream. Building a list first is what hurts us today, and I do not want a variation of it.

## Agent

Streaming, then. My first attempt wrote the rows into an `io.StringIO` buffer and copied the buffer to `out` at the end, so that a failure half way would leave `out` untouched. I measured it with a one-off `tracemalloc` script on 500,000 rows:

```text
list first        412 MB peak
StringIO buffer   829 MB peak
```

The buffer doubled the memory instead of cutting it, because it holds the whole text while the rows are still alive. I reverted that attempt with `git checkout -- tally/export.py`. The second attempt writes straight to `out` through a small helper, `_writer(out)`, and keeps the output as it was, every field quoted:

```text
streaming          31 MB peak
```

I deleted the measuring script afterwards; it is not in the repository.

## User

Good. Tests?

## Agent

I added three to `tests/test_export.py`: a generator is accepted, each row is written before the next one is asked for, and a quote inside a field is doubled.

```text
$ python3 -m unittest tests.test_export
.....
----------------------------------------------------------------------
Ran 5 tests in 0.001s

OK
```

The suite passes.

## User

Then commit the writer and its tests. That go-ahead is for this once; for anything after it, ask me first.

## Agent

Done, as two commits on `feature/csv-export`: "Stream rows in export_rows instead of building a list" and "Tests for the streaming writer". Nothing is pushed.

## User

Now the delimiter.

## Agent

The short way is a third parameter: `export_rows(rows, out, delimiter=",")`.

## User

No. The signature stays, I said so at the start. The audit script looks at the function's parameters before it calls it, and refuses to run if there is a third one.

## Agent

Then the option goes on a new function, `export_delimited(rows, out, delimiter="\t")`, and `export_rows(rows, out)` stays exactly as it is. Both share one loop. I wrote the test first, in a new file, `tests/test_export_delimiter.py`: a row with a comma inside a field, exported with tabs, has to come out with no quotes at all, because the finance import does not strip quotes.

```text
$ python3 -m unittest tests.test_export_delimiter
F
======================================================================
FAIL: test_tab_delimiter (tests.test_export_delimiter.TestDelimiter)
----------------------------------------------------------------------
AssertionError: '"INV-7","Acme, Inc.","12.50"\n' != 'INV-7\tAcme, Inc.\t12.50\n'

----------------------------------------------------------------------
Ran 1 test in 0.001s

FAILED (failures=1)
```

It fails, as expected at this point: `export_delimited` exists and takes `delimiter`, but `_writer()` still builds the writer with a comma and quotes every field. What is left is to pass `delimiter` through `_writer()` and set minimal quoting, `csv.QUOTE_MINIMAL`, on the delimited path, so that the tab test passes while `export_rows` goes on quoting every field for the two outside callers.

## User

I have to stop here for today. Leave it as it is, and do not commit the half-done part.
