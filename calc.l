%option noyywrap

%{
  #include "calc.tab.h"
  #include <stdlib.h>
  #include <string.h>
%}

/* macros */
DIGIT   [0-9]
NUM     ({DIGIT}+(\.{DIGIT}*)?|\.{DIGIT}+)([eE][+-]?{DIGIT}+)?
IDENT   [A-Za-z_][A-Za-z0-9_]*
QUITKW  ([qQ][uU][iI][tT])|([eE][xX][iI][tT])

%%

[ \t\r]+                    /* skip whitespace */ ;
\n                          return '\n';

"("                         return '(';
")"                         return ')';
"+"                         return '+';
"-"                         return '-';
"*"                         return '*';
"/"                         return '/';
"%"                         return '%';
"^"                         return '^';
"="                         return '=';

{QUITKW}                    return QUIT;
{NUM}                       { yylval.dval = strtod(yytext, NULL); return NUMBER; }
{IDENT}                     { yylval.sval = strdup(yytext); return IDENT; }

.                           /* ignore */ ;

%%
