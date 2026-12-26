url=${1:-http://203.0.113.10:8080/weights.bin}     # a file of 10,000,000 bytes
curl -sL -o /dev/null -w 'whole file: %{time_total} s\n' $url
for part in 0-2499999 2500000-4999999 5000000-7499999 7500000-9999999
do
  curl -sL -o /dev/null -r $part -w 'one part: %{time_total} s, status %{http_code}\n' $url &
done
wait
