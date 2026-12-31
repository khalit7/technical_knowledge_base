# TOO BIG: the second RUN hides the file, the first layer keeps it
FROM alpine:3
RUN head -c 100000000 /dev/zero > /download.bin
RUN rm /download.bin
