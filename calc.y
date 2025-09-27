%{
  #include <stdio.h>
  #include <math.h>
  #include <stdlib.h>
  #include <string.h>

  void yyerror(const char *s) { fprintf(stderr, "error: %s\n", s); }
  int yylex(void);

  typedef struct { char name[64]; double val; int used; } slot_t;
  static slot_t table[128];

  static int find_slot(const char* name) {
    for (int i=0;i<128;i++) if (table[i].used && strcmp(table[i].name,name)==0) return i;
    for (int i=0;i<128;i++) if (!table[i].used) { strncpy(table[i].name,name,63); table[i].name[63]='\0'; table[i].used=1; return i; }
    return -1;
  }
  static void set_var(const char* name, double v) {
    int i = find_slot(name);
    if (i>=0) table[i].val = v; else fprintf(stderr,"error: symbol table full\n");
  }
  static double get_var(const char* name) {
    for (int i=0;i<128;i++) if (table[i].used && strcmp(table[i].name,name)==0) return table[i].val;
    fprintf(stderr,"error: undefined variable '%s'\n", name);
    return 0.0;
  }

  static int is_builtin(const char* s) {
    return !strcmp(s,"sqrt")||!strcmp(s,"sin")||!strcmp(s,"cos")||!strcmp(s,"tan")
        || !strcmp(s,"log") || !strcmp(s,"exp") || !strcmp(s,"abs");
  }
  static double call_builtin(const char* s, double x) {
    if (!strcmp(s,"sqrt")) return sqrt(x);
    if (!strcmp(s,"sin"))  return sin(x);
    if (!strcmp(s,"cos"))  return cos(x);
    if (!strcmp(s,"tan"))  return tan(x);
    if (!strcmp(s,"log"))  return log(x);
    if (!strcmp(s,"exp"))  return exp(x);
    if (!strcmp(s,"abs"))  return fabs(x);
    fprintf(stderr,"error: unknown function '%s'\n", s);
    return 0.0;
  }
%}

%union { double dval; char* sval; }

%token <dval> NUMBER
%token <sval> IDENT
%token QUIT
%type  <dval> expr

%left '+' '-'
%left '*' '/' '%'
%right '^'
%right UMINUS

%%

input
  : /* empty */
  | input line
  ;

line
  : '\n'                         { printf("calc> "); }
  | QUIT '\n'                    { puts("bye!"); YYACCEPT; }
  | IDENT '=' expr '\n'          { set_var($1, $3); printf("%s = %.10g\ncalc> ", $1, $3); }
  | expr '\n'                    { printf("[[RESULT]] %.10g\ncalc> ", $1); }
  ;

expr
  : NUMBER
  | IDENT                        { $$ = get_var($1); }
  | IDENT '(' expr ')'           { $$ = is_builtin($1) ? call_builtin($1,$3) : (fprintf(stderr,"error: unknown function '%s'\n",$1),0.0); }
  | expr '+' expr                { $$ = $1 + $3; }
  | expr '-' expr                { $$ = $1 - $3; }
  | expr '*' expr                { $$ = $1 * $3; }
  | expr '/' expr                { $$ = ($3==0 ? (fprintf(stderr,"error: divide by zero\n"),0.0) : $1 / $3); }
  | expr '%' expr                { $$ = ($3==0 ? (fprintf(stderr,"error: mod by zero\n"),0.0) : fmod($1,$3)); }
  | expr '^' expr                { $$ = pow($1,$3); }
  | '-' expr %prec UMINUS        { $$ = -$2; }
  | '(' expr ')'                 { $$ = $2; }
  ;

%%

int main(void) {
    printf("Welcome to the calculator! Type expressions or 'quit' to exit.\n");
    printf("calc> ");
    yyparse();
    return 0;
}
