import ast
import logging
from typing import Dict, Any

logger = logging.getLogger("co_scientist.sandbox")

class CodeSandbox:
    """Safe validator for computational protocol scripts and data science code."""
    
    @staticmethod
    def validate_python_code(code: str) -> Dict[str, Any]:
        if not code or not code.strip():
            return {"valid": False, "error": "Empty code block"}
        
        # Check syntax with AST
        try:
            tree = ast.parse(code)
        except SyntaxError as e:
            return {"valid": False, "error": f"SyntaxError on line {e.lineno}: {e.msg}"}
        
        # Security checks for prohibited modules
        dangerous_imports = {"os.system", "shutil.rmtree", "subprocess", "ctypes"}
        found_dangerous = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name in dangerous_imports:
                        found_dangerous.append(alias.name)
            elif isinstance(node, ast.ImportFrom):
                if node.module in dangerous_imports:
                    found_dangerous.append(node.module)
        
        if found_dangerous:
            return {
                "valid": False, 
                "error": f"Security warning: detected restricted imports ({', '.join(found_dangerous)})"
            }
        
        # Count classes, functions, and docstrings
        functions = [n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]
        classes = [n.name for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]
        
        return {
            "valid": True,
            "classes": classes,
            "functions": functions,
            "num_lines": len(code.splitlines())
        }

code_sandbox = CodeSandbox()
