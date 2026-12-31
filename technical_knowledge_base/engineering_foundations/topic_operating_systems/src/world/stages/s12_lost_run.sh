$PYT -V
echo '-- with the GIL (PYTHON_GIL=1)'; PYTHON_GIL=1 taskset -c 8,9 $PYT s12_lost.py
echo '-- without it (PYTHON_GIL=0)'; PYTHON_GIL=0 taskset -c 8,9 $PYT s12_lost.py
echo '-- what counter += 1 is made of:'; $PYT -c "import dis, s12_lost; print(*[f'  {i.opname} {i.argrepr}' for i in dis.get_instructions(s12_lost.plain) if i.opname in ('LOAD_GLOBAL', 'LOAD_SMALL_INT', 'BINARY_OP', 'STORE_GLOBAL')][2:], sep='\n')"
