import select

f = open("jobs.py")
waiting = select.epoll()
waiting.register(f, select.EPOLLIN)
