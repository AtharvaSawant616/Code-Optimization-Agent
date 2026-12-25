#import logging
from radon.complexity import cc_visit
from radon.metrics import mi_visit
import tkinter as tk
from tkinter import filedialog
import ast
import difflib
from ollama import chat
from ollama import ChatResponse
import ollama
import lizard
from pathlib import Path
from tree_sitter import Language, Parser
import tree_sitter_typescript as ts
import shutil
import subprocess
import sys
import tempfile

#extensions=[".py",".ts"] #
LANGUAGES={".py":"Python",".ts":"TypeScript"}
def code_reader():
    root = tk.Tk()
    root.withdraw()

    file_path = filedialog.askopenfilename(
        title="Select a file to open",
        filetypes=(("Python files", "*.py"), ("TypeScript files", "*.ts"), ("All files", "*.*"))
    )
    if not file_path:
        return None, None
    with open(file_path,"r",encoding="utf-8") as file:
        return (file.read(),file_path)

def find_error(node):
    if node.type == "ERROR" or node.is_missing:
        return node
    for child in node.children:
        found = find_error(child)
        if found:
            return found
    return None

def code_checker(ext,code):
    if ext==".py":
        try:
            ast.parse(code)
            return (True, None)
        except SyntaxError as e:
            #logging.exception("ERROR:Code has invalid syntax.")
            return (False, f"line {e.lineno}:{e.msg}")
    elif ext==".ts":
        LANGUAGE = Language(ts.language_typescript())
        p = Parser(LANGUAGE)
        tree = p.parse(bytes(code,"utf-8"))
        if not tree.root_node.has_error:
            return (True,None)
        node = find_error(tree.root_node)
        return (False,f"Near line {node.start_point[0] + 1}: syntax error")
    else:
        raise ValueError(f"Unsupported File Extension:{ext}")

def analyze(ext,code):
    if ext == ".py":
        complexity_block = cc_visit(code)
        for block in complexity_block:
            print(f"Name: {block.name} | Complexity: {block.complexity}")

        maintainability_score = mi_visit(code,multi=True)
        print(f"Maintainability score: {maintainability_score:.2f}")
        report = {
            "complexity":{block.name:block.complexity for block in complexity_block},
            "maintainability":maintainability_score
            }
    elif ext in LANGUAGES:
        file_analysis = lizard.analyze_file.analyze_source_code("source" + ext,code)
        for f in file_analysis.function_list:
            print(f"Name: {f.name}")
            print(f"Complexity: {f.cyclomatic_complexity}")
        report = {
            "complexity":{f.name: f.cyclomatic_complexity for f in file_analysis.function_list},
            "maintainability":None
        }
    else:
        raise ValueError(f"Unsupported file extension:{ext}")

    return report

def optimize(ext,code,report):
    language=LANGUAGES[ext]
    user_prompt = 'You are an expert code optimizer. You need to read the code provided to you,' \
    ' analyze it completely (including the code file extension) and optimize it for better quality and maintainability in a production environment' \
    f' without altering the main functionality or breaking anything. Here is the code:{code}, here is the syntax language:{language},' \
    f' and here is the report:{report}. ONLY return the complete {language} code, and give complete explanations of what was optimized and why by writing comments next to any line of code.' \
    ' -DO NOT use any assumptions.' \
    ' -DO NOT write any invalid syntax.' \
    ' -DO NOT change the original output in any way.' \
    ' -Research and use the most appropriate data structures according to the requirements.' \
    ' -Ensure that the code is easily readable and easily understandable for a human.'
    try:
        response:ChatResponse = chat(
            model='gemma4:e2b',
            messages=[
                {
                'role':'user',
                'content':user_prompt,
                },
            ],
        )
    except ollama.ResponseError as e:
        print(f"Error occurred in model usage:{e.status_code}")
        print(f"Error description:{e.error}")
        return None
    except ConnectionError as e2:
        print("Ollama not active. Try running Ollama first.")
        return None
    final_code = response['message']['content'].strip().splitlines()
    start = None
    end = None
    for i, line in enumerate(final_code):
        if line.startswith("```"):
            start = i
            break
    if start == None:
        return '\n'.join(final_code)
    for i, line in enumerate(final_code[start + 1:],start + 1):    
        if line.startswith("```"):
            end = i
            break
    if end == None:
        return '\n'.join(final_code[start + 1:])
    return '\n'.join(final_code[start + 1:end])

def show_code(old,new):
    diff = difflib.unified_diff(
        old.splitlines(),
        new.splitlines(),
        fromfile = 'old_code',
        tofile = 'new_code',
        lineterm=''
    )
    diff_output = '\n'.join(diff)
    if diff_output:
        print(diff_output)
    else:
        print("No difference in code.")    

def main():
    code, file_path = code_reader()
    if code is None or file_path is None:
        print("Action is cancelled")
        return None
    elif not code.strip():
        print("File is empty")
        return None
    ext = Path(file_path).suffix.lower()
    if ext not in LANGUAGES:
        print("Invalid code file extension.")
        return None
    ok1,error1 = code_checker(ext,code)
    if not ok1:
        print("Your code has an error:",error1)
        return None
    report = analyze(ext,code)
    new_code = optimize(ext,code,report)
    if new_code is None or not new_code.strip():
        print("No code returned by model.")
        return None
    ok2,error2 = code_checker(ext,new_code)
    if not ok2:
        print("The model returned invalid code:",error2)
        return None
    show_code(code,new_code)
    report2 = analyze(ext, new_code)
    print("Old code analysis:",report)
    print("New code analysis:",report2)

if __name__=="__main__":
    main()