BISON ?= /Library/Developer/CommandLineTools/usr/bin/bison
FLEX  ?= /Library/Developer/CommandLineTools/usr/bin/flex
CC    ?= cc

all: calc

calc: calc.tab.c lex.yy.c
	$(CC) -o $@ calc.tab.c lex.yy.c -lm

calc.tab.c calc.tab.h: calc.y
	$(BISON) -d calc.y

lex.yy.c: calc.l calc.tab.h
	$(FLEX) calc.l

clean:
	rm -f calc calc.tab.c calc.tab.h lex.yy.c
