set breakpoint pending on
set debuginfod enabled off
set pagination off
break __cudaLaunchKernel
run
continue
bt 11
kill
quit
