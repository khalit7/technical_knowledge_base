"""Lesson 2: the same connection with exactly one packet lost: the question itself."""
import runpy, sys, os
sys.argv.append('lost'); runpy.run_path(os.path.join(os.path.dirname(__file__), 's02_tcp.py'), run_name='__main__')
