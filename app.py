import streamlit as st
from interpreter import Lexer, Parser, Interpreter

st.set_page_config(page_title="Mini Language Interpreter", layout="wide")

st.title("🧠 Mini Language Interpreter")

user_code = st.text_area("Write your code:", height=200, placeholder="Example:\nint a = 5; printf(a);")

if st.button("Run Code"):
    try:
        lexer = Lexer(user_code)
        parser = Parser(lexer)
        ast = parser.parse()
        st.subheader("📘 Abstract Syntax Tree")
        st.write(ast)

        interpreter = Interpreter()
        output = interpreter.interpret(ast)

        st.subheader("🖨️ Output")
        st.code(output, language="text")
    except Exception as e:
        st.error(f"Error: {e}")
