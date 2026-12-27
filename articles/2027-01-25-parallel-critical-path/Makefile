.PHONY: all
all: F.done

A.done:
	@python3 worker.py A 3
B.done:
	@python3 worker.py B 2
C.done: A.done
	@python3 worker.py C 4
D.done: A.done
	@python3 worker.py D 2
E.done: B.done
	@python3 worker.py E 2
F.done: C.done D.done E.done
	@python3 worker.py F 1
