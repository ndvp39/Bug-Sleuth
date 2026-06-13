# GRAPHREPORT
**Target:** `C:\AI_Agents_MSC_course\HW4\data\tqdm\tqdm`  
**Generated:** 2026-06-13 11:07 UTC

## Summary
| Metric | Value |
|---|---|
| Nodes | 326 |
| Edges | 500 |
| Communities | 26 |
| EXTRACTED edges | 500 |
| INFERRED edges | 0 |
| AMBIGUOUS edges | 0 |

## Hub Nodes (high betweenness centrality)
- `std`
- `utils`
- `std.tqdm`

## Bridge Nodes (articulation points)
- `cli`
- `std`
- `keras.TqdmCallback`
- `keras`
- `auto`
- `notebook.tqdm_notebook`
- `notebook`
- `utils._OrderedDict`
- `utils`
- `utils.FormatReplace`
- `utils.Comparable`
- `utils.ObjectWrapper`
- `utils.SimpleTextIOWrapper`
- `utils.CallbackIOWrapper`
- `gui.tqdm_gui`
- `gui`
- `_monitor`
- `_monitor.TMonitor`
- `std.TqdmWarning`
- `std.TqdmDefaultWriteLock`
- `std.Bar`
- `std.tqdm`
- `_tqdm_pandas`
- `__init__`
- `contrib.DummyTqdmFile`
- `contrib`
- `contrib.concurrent`
- `tests.tests_concurrent`
- `tests.tests_contrib`
- `tests.tests_itertools.NoLenIter`
- `tests.tests_itertools`
- `tests.tests_main.Null`
- `tests.tests_main`
- `tests.tests_pandas`
- `tests.tests_perf.MockIO`
- `tests.tests_perf`
- `tests.tests_synchronisation.FakeSleep`
- `tests.tests_synchronisation`
- `tests.tests_tqdm.DiscreteTimer`
- `tests.tests_tqdm.UnicodeIO`
- `tests.tests_tqdm.WriteTypeChecker`
- `tests.tests_tqdm`

## God Nodes (high out-degree + high centrality)
- `std.tqdm`
- `utils`
- `std`

## Communities
### Community 0 (72 nodes)
- `tests.tests_tqdm`
- `tests.tests_tqdm.DeprecationError`
- `tests.tests_tqdm._rlock_creation_target`
- `tests.tests_tqdm.backendCheck`
- `tests.tests_tqdm.closing`
- `tests.tests_tqdm.cpu_timify`
- `tests.tests_tqdm.get_bar`
- `tests.tests_tqdm.pos_line_diff`
- `tests.tests_tqdm.posttest`
- `tests.tests_tqdm.pretest`
- *(more...)*

### Community 1 (40 nodes)
- `std.tqdm`
- `std.tqdm.__bool__`
- `std.tqdm.__del__`
- `std.tqdm.__enter__`
- `std.tqdm.__exit__`
- `std.tqdm.__hash__`
- `std.tqdm.__init__`
- `std.tqdm.__iter__`
- `std.tqdm.__len__`
- `std.tqdm.__new__`
- *(more...)*

### Community 2 (37 nodes)
- `_tqdm`
- `_tqdm_gui`
- `_tqdm_notebook`
- `_utils`
- `auto`
- `autonotebook`
- `gui`
- `gui.tgrange`
- `notebook`
- `notebook.tnrange`
- *(more...)*

### Community 3 (20 nodes)
- `__init__`
- `__init__.tnrange`
- `__init__.tqdm_notebook`
- `__main__`
- `_main`
- `_monitor`
- `_monitor.TMonitor`
- `_monitor.TMonitor.__init__`
- `_monitor.TMonitor.exit`
- `_monitor.TMonitor.get_instances`
- *(more...)*

### Community 4 (18 nodes)
- `tests.tests_perf`
- `tests.tests_perf.MockIO`
- `tests.tests_perf.MockIO.write`
- `tests.tests_perf.assert_performance`
- `tests.tests_perf.checkCpuTime`
- `tests.tests_perf.cpu_sleep`
- `tests.tests_perf.get_relative_time`
- `tests.tests_perf.relative_timer`
- `tests.tests_perf.retry_on_except`
- `tests.tests_perf.simple_progress`
- *(more...)*

### Community 5 (13 nodes)
- `tests.tests_synchronisation`
- `tests.tests_synchronisation.FakeSleep`
- `tests.tests_synchronisation.FakeSleep.__init__`
- `tests.tests_synchronisation.FakeSleep.sleep`
- `tests.tests_synchronisation.FakeTqdm`
- `tests.tests_synchronisation.incr`
- `tests.tests_synchronisation.incr_bar`
- `tests.tests_synchronisation.make_create_fake_sleep_event`
- `tests.tests_synchronisation.test_imap`
- `tests.tests_synchronisation.test_monitor_thread`
- *(more...)*

### Community 6 (12 nodes)
- `utils._OrderedDict`
- `utils._OrderedDict.__delitem__`
- `utils._OrderedDict.__init__`
- `utils._OrderedDict.__iter__`
- `utils._OrderedDict.__reduce__`
- `utils._OrderedDict.__repr__`
- `utils._OrderedDict.__reversed__`
- `utils._OrderedDict.__setitem__`
- `utils._OrderedDict.clear`
- `utils._OrderedDict.copy`
- *(more...)*

### Community 7 (11 nodes)
- `utils.CallbackIOWrapper`
- `utils.CallbackIOWrapper.__init__`
- `utils.ObjectWrapper`
- `utils.ObjectWrapper.__getattr__`
- `utils.ObjectWrapper.__init__`
- `utils.ObjectWrapper.__setattr__`
- `utils.ObjectWrapper.wrapper_getattr`
- `utils.ObjectWrapper.wrapper_setattr`
- `utils.SimpleTextIOWrapper`
- `utils.SimpleTextIOWrapper.__init__`
- *(more...)*

### Community 8 (9 nodes)
- `notebook.tqdm_notebook`
- `notebook.tqdm_notebook.__init__`
- `notebook.tqdm_notebook.__iter__`
- `notebook.tqdm_notebook.close`
- `notebook.tqdm_notebook.display`
- `notebook.tqdm_notebook.moveto`
- `notebook.tqdm_notebook.reset`
- `notebook.tqdm_notebook.status_printer`
- `notebook.tqdm_notebook.update`

### Community 9 (9 nodes)
- `tests.tests_pandas`
- `tests.tests_pandas.test_pandas_apply_args_deprecation`
- `tests.tests_pandas.test_pandas_data_frame`
- `tests.tests_pandas.test_pandas_deprecation`
- `tests.tests_pandas.test_pandas_groupby_apply`
- `tests.tests_pandas.test_pandas_leave`
- `tests.tests_pandas.test_pandas_rolling_expanding`
- `tests.tests_pandas.test_pandas_series`
- `tests.tests_pandas.test_pandas_setup`

### Community 10 (8 nodes)
- `contrib`
- `contrib.DummyTqdmFile`
- `contrib.DummyTqdmFile.write`
- `contrib._tmap`
- `contrib._tzip`
- `contrib.tenumerate`
- `contrib.tmap`
- `contrib.tzip`

### Community 11 (8 nodes)
- `std.TqdmDefaultWriteLock`
- `std.TqdmDefaultWriteLock.__enter__`
- `std.TqdmDefaultWriteLock.__exit__`
- `std.TqdmDefaultWriteLock.__init__`
- `std.TqdmDefaultWriteLock.acquire`
- `std.TqdmDefaultWriteLock.create_mp_lock`
- `std.TqdmDefaultWriteLock.create_th_lock`
- `std.TqdmDefaultWriteLock.release`

### Community 12 (8 nodes)
- `tests.tests_main`
- `tests.tests_main.Null`
- `tests.tests_main.Null.__call__`
- `tests.tests_main.Null.__getattr__`
- `tests.tests_main._sh`
- `tests.tests_main.test_exceptions`
- `tests.tests_main.test_main`
- `tests.tests_main.test_manpath`

### Community 13 (8 nodes)
- `tests.tests_tqdm.UnicodeIO`
- `tests.tests_tqdm.UnicodeIO.__init__`
- `tests.tests_tqdm.UnicodeIO.__len__`
- `tests.tests_tqdm.UnicodeIO.getvalue`
- `tests.tests_tqdm.UnicodeIO.read`
- `tests.tests_tqdm.UnicodeIO.seek`
- `tests.tests_tqdm.UnicodeIO.tell`
- `tests.tests_tqdm.UnicodeIO.write`

### Community 14 (7 nodes)
- `keras`
- `keras.TqdmCallback`
- `keras.TqdmCallback.__init__`
- `keras.TqdmCallback.bar2callback`
- `keras.TqdmCallback.on_epoch_begin`
- `keras.TqdmCallback.on_train_begin`
- `keras.TqdmCallback.on_train_end`

### Community 15 (7 nodes)
- `utils.Comparable`
- `utils.Comparable.__eq__`
- `utils.Comparable.__ge__`
- `utils.Comparable.__gt__`
- `utils.Comparable.__le__`
- `utils.Comparable.__lt__`
- `utils.Comparable.__ne__`

### Community 16 (6 nodes)
- `gui.tqdm_gui`
- `gui.tqdm_gui.__init__`
- `gui.tqdm_gui.__iter__`
- `gui.tqdm_gui.close`
- `gui.tqdm_gui.display`
- `gui.tqdm_gui.update`

### Community 17 (6 nodes)
- `tests.tests_contrib`
- `tests.tests_contrib.incr`
- `tests.tests_contrib.test_enumerate`
- `tests.tests_contrib.test_enumerate_numpy`
- `tests.tests_contrib.test_map`
- `tests.tests_contrib.test_zip`

### Community 18 (5 nodes)
- `contrib.concurrent`
- `contrib.concurrent._executor_map`
- `contrib.concurrent.cpu_count`
- `contrib.concurrent.process_map`
- `contrib.concurrent.thread_map`

### Community 19 (5 nodes)
- `tests.tests_itertools`
- `tests.tests_itertools.NoLenIter`
- `tests.tests_itertools.NoLenIter.__init__`
- `tests.tests_itertools.NoLenIter.__iter__`
- `tests.tests_itertools.test_product`

### Community 20 (4 nodes)
- `tests.tests_concurrent`
- `tests.tests_concurrent.incr`
- `tests.tests_concurrent.test_process_map`
- `tests.tests_concurrent.test_thread_map`

### Community 21 (4 nodes)
- `tests.tests_tqdm.DiscreteTimer`
- `tests.tests_tqdm.DiscreteTimer.__init__`
- `tests.tests_tqdm.DiscreteTimer.sleep`
- `tests.tests_tqdm.DiscreteTimer.time`

### Community 22 (3 nodes)
- `tests.tests_tqdm.WriteTypeChecker`
- `tests.tests_tqdm.WriteTypeChecker.__init__`
- `tests.tests_tqdm.WriteTypeChecker.write`

### Community 23 (2 nodes)
- `contrib.itertools`
- `contrib.itertools.product`

### Community 24 (2 nodes)
- `tests.tests_keras`
- `tests.tests_keras.test_keras`

### Community 25 (2 nodes)
- `tests.tests_version`
- `tests.tests_version.test_version`
