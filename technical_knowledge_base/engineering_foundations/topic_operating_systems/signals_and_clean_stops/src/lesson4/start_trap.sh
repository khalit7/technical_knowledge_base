echo "preparing"
python3 small_job.py &
job=$!
trap 'kill -TERM $job' TERM
wait $job
wait $job
code=$?
echo "the job ended with $code"
exit $code
