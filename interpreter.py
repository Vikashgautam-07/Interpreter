# interpreter.py
# ---------------------------------
# Simple custom language interpreter
# Supports: int, string, printf, scanf, arithmetic, and assignments.

INT = 'INT'
STRING = 'STRING'
ID = 'ID'
ASSIGN = 'ASSIGN'
PLUS = 'PLUS'
MINUS = 'MINUS'
MUL = 'MUL'
DIV = 'DIV'
LPAREN = 'LPAREN'
RPAREN = 'RPAREN'
SEMI = 'SEMI'
PRINT = 'PRINT'
SCAN = 'SCAN'
INT_CONST = 'INT_CONST'
STRING_LITERAL = 'STRING_LITERAL'
EOF = 'EOF'


# ---------------- Lexer ----------------
class Lexer:
    def __init__(self, text):
        self.text = text
        self.pos = 0
        self.current_char = self.text[self.pos] if self.text else None

    def advance(self):
        self.pos += 1
        if self.pos < len(self.text):
            self.current_char = self.text[self.pos]
        else:
            self.current_char = None

    def skip_whitespace(self):
        while self.current_char is not None and self.current_char.isspace():
            self.advance()

    def get_string_literal(self):
        result = ''
        self.advance()  # Skip opening quote
        while self.current_char is not None and self.current_char != '"':
            result += self.current_char
            self.advance()
        self.advance()  # Skip closing quote
        return result

    def get_next_token(self):
        while self.current_char is not None:
            if self.current_char.isspace():
                self.skip_whitespace()
                continue

            if self.current_char.isdigit():
                value = ''
                while self.current_char is not None and self.current_char.isdigit():
                    value += self.current_char
                    self.advance()
                return (INT_CONST, int(value))

            if self.current_char.isalpha():
                value = ''
                while self.current_char is not None and (self.current_char.isalnum() or self.current_char == '_'):
                    value += self.current_char
                    self.advance()
                if value == 'int':
                    return (INT, value)
                if value == 'string':
                    return (STRING, value)
                if value == 'printf':
                    return (PRINT, value)
                if value == 'scanf':
                    return (SCAN, value)
                return (ID, value)

            if self.current_char == '+':
                self.advance(); return (PLUS, '+')
            if self.current_char == '-':
                self.advance(); return (MINUS, '-')
            if self.current_char == '*':
                self.advance(); return (MUL, '*')
            if self.current_char == '/':
                self.advance(); return (DIV, '/')
            if self.current_char == '=':
                self.advance(); return (ASSIGN, '=')
            if self.current_char == '(':
                self.advance(); return (LPAREN, '(')
            if self.current_char == ')':
                self.advance(); return (RPAREN, ')')
            if self.current_char == ';':
                self.advance(); return (SEMI, ';')
            if self.current_char == '"':
                string_value = self.get_string_literal()
                return (STRING_LITERAL, string_value)

            raise Exception(f"Invalid character: {self.current_char}")

        return (EOF, None)


# ---------------- Parser ----------------
class Parser:
    def __init__(self, lexer):
        self.lexer = lexer
        self.current_token = self.lexer.get_next_token()

    def eat(self, token_type):
        if self.current_token[0] == token_type:
            self.current_token = self.lexer.get_next_token()
        else:
            raise Exception(f"Unexpected token {self.current_token[1]}")

    def factor(self):
        token = self.current_token
        if token[0] == INT_CONST:
            self.eat(INT_CONST)
            return ('int', token[1])
        elif token[0] == STRING_LITERAL:
            self.eat(STRING_LITERAL)
            return ('string', token[1])
        elif token[0] == ID:
            self.eat(ID)
            return ('var', token[1])
        elif token[0] == LPAREN:
            self.eat(LPAREN)
            expr = self.expr()
            self.eat(RPAREN)
            return expr
        else:
            raise Exception(f"Unexpected factor {token[0]}")

    def term(self):
        node = self.factor()
        while self.current_token[0] in (MUL, DIV):
            token = self.current_token
            self.eat(token[0])
            node = (token[0], node, self.factor())
        return node

    def expr(self):
        node = self.term()
        while self.current_token[0] in (PLUS, MINUS):
            token = self.current_token
            self.eat(token[0])
            node = (token[0], node, self.term())
        return node

    def assignment(self):
        var = self.current_token
        self.eat(ID)
        self.eat(ASSIGN)
        expr = self.expr()
        return ('assign', var[1], expr)

    def declaration(self):
        if self.current_token[0] == INT:
            self.eat(INT)
            var = self.current_token
            self.eat(ID)
            if self.current_token[0] == ASSIGN:
                self.eat(ASSIGN)
                expr = self.expr()
                return ('declare_assign', 'int', var[1], expr)
            return ('declare', 'int', var[1])
        elif self.current_token[0] == STRING:
            self.eat(STRING)
            var = self.current_token
            self.eat(ID)
            if self.current_token[0] == ASSIGN:
                self.eat(ASSIGN)
                expr = self.expr()
                return ('declare_assign', 'string', var[1], expr)
            return ('declare', 'string', var[1])

    def printf(self):
        self.eat(PRINT)
        self.eat(LPAREN)
        expr = self.expr()
        self.eat(RPAREN)
        return ('printf', expr)

    def scanf(self):
        self.eat(SCAN)
        self.eat(LPAREN)
        var = self.current_token
        self.eat(ID)
        self.eat(RPAREN)
        return ('scanf', var[1])

    def statement(self):
        if self.current_token[0] in (INT, STRING):
            return self.declaration()
        elif self.current_token[0] == ID:
            return self.assignment()
        elif self.current_token[0] == PRINT:
            return self.printf()
        elif self.current_token[0] == SCAN:
            return self.scanf()
        else:
            raise Exception(f"Invalid statement {self.current_token[0]}")

    def parse(self):
        statements = []
        while self.current_token[0] != EOF:
            stmt = self.statement()
            self.eat(SEMI)
            statements.append(stmt)
        return statements


# ---------------- Interpreter ----------------
class Interpreter:
    def __init__(self):
        self.variables = {}

    def eval_expr(self, node):
        if node[0] == 'int':
            return node[1]
        elif node[0] == 'string':
            return node[1]
        elif node[0] == 'var':
            return self.variables.get(node[1], None)
        elif node[0] in (PLUS, MINUS, MUL, DIV):
            left = self.eval_expr(node[1])
            right = self.eval_expr(node[2])
            if node[0] == PLUS: return left + right
            if node[0] == MINUS: return left - right
            if node[0] == MUL: return left * right
            if node[0] == DIV: return left / right

    def interpret(self, statements):
        output = ""
        for stmt in statements:
            kind = stmt[0]
            if kind == 'declare':
                _, typ, var = stmt
                self.variables[var] = 0 if typ == 'int' else ""
            elif kind == 'declare_assign':
                _, typ, var, expr = stmt
                self.variables[var] = self.eval_expr(expr)
            elif kind == 'assign':
                _, var, expr = stmt
                self.variables[var] = self.eval_expr(expr)
            elif kind == 'printf':
                val = self.eval_expr(stmt[1])
                output += str(val) + "\n"
            elif kind == 'scanf':
                var = stmt[1]
                # In Streamlit, no input(), so we just set empty
                self.variables[var] = None
        return output.strip()
