# The chart on my profile

`tests-light.svg` and `tests-dark.svg` show how many tests my projects have, over time.

- `tests.json` holds the numbers: for each project, the days on which the number of tests changed. I counted them from the git history, at every commit on `main`: `pytest --collect-only` for chronobot, and Pester's own count for StayGone and joplin-reading-copy.
- `make_chart.py` draws the two pictures from `tests.json`. It only needs Python:

```
python charts/make_chart.py
```

To update the chart: add the new day and number to `tests.json` and run the script.
