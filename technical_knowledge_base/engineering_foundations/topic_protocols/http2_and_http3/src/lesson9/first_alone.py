"""twenty_calls.py's first burst, with httpcore changed so that it does not wait for the server's settings before the second request.   python first_alone.py kept|changed"""
import inspect, runpy, sys
import httpcore._async.http2 as m
how = sys.argv.pop(1)
if how == "changed":
    s = inspect.getsource(m); assert s.count("self._max_streams = 1\n") == 1
    exec(compile(s.replace("self._max_streams = 1\n", "self._max_streams = 100\n"), "changed", "exec"), m.__dict__)
sys.argv[1:] = ["2"]; runpy.run_path("/mine/twenty_calls.py", run_name="__main__")
