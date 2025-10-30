import ast

DivisionOps = (ast.Div, ast.FloorDiv, ast.Mod)

class Division_By_Zero_Detector(ast.NodeTransformer):
    def __init__(self, source):
        self.source = source
        self.variable_values = {}
        self.errors = []


    def report(self, lineno, col, message):
        self.errors.append({"lineno": lineno, "col": col, "message": message})

    def calculation(self, node, variable_values):
        if isinstance(node, ast.Constant):
            if isinstance(node.value, (int, float)):
                return node.value
            return None

        if isinstance(node, ast.Name):
            return variable_values.get(node.id, None)

        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            val = self.calculation(node.operand, variable_values)
            if isinstance(val, (int, float)):
                return -val
            return None

        if isinstance(node, ast.BinOp):
            left = self.calculation(node.left, variable_values)
            right = self.calculation(node.right, variable_values)

            if isinstance(node.op, ast.Mult):
                if (isinstance(left, (int, float)) and left == 0) or (isinstance(right, (int, float)) and right == 0):
                    return 0

            if isinstance(node.op, ast.Sub):
                if isinstance(node.left, ast.Name) and isinstance(node.right, ast.Name) and node.left.id == node.right.id:
                    return 0

            if isinstance(left, (int, float)) and isinstance(right, (int, float)):
                if isinstance(node.op, ast.Add):
                    return left + right
                if isinstance(node.op, ast.Sub):
                    return left - right
                if isinstance(node.op, ast.Mult):
                    return left * right
                if isinstance(node.op, ast.Pow):
                    return left ** right
                if isinstance(node.op, ast.Div):
                    try:
                        return left / right
                    except ZeroDivisionError:
                        return None
                if isinstance(node.op, ast.FloorDiv):
                    try:
                        return left // right
                    except ZeroDivisionError:
                        return None
                if isinstance(node.op, ast.Mod):
                    try:
                        return left % right
                    except ZeroDivisionError:
                        return None
            # Перестраховка
            # if isinstance(right, (int, float)) and right == 0:
            #     return 0
            return None
        return None

    def visit_Assign(self, node):
        calculation = self.calculation(node.value, self.variable_values)
        if isinstance(calculation, (int, float)):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    self.variable_values[target.id] = calculation
        self.generic_visit(node)

    def visit_AugAssign(self, node):
        if type(node.op) in DivisionOps:
            divider = self.calculation(node.value, self.variable_values)
            if divider == 0:
                lineno = node.value.lineno
                col = node.value.col_offset
                msg = f"Possible division by zero: divider looks like 0"
                self.report(lineno, col, msg)
        self.generic_visit(node)

    def visit_BinOp(self, node):
        if type(node.op) in DivisionOps:
            divider = self.calculation(node.right, self.variable_values)
            if divider == 0:
                lineno = node.right.lineno
                col = node.right.col_offset
                msg = f"Possible division by zero: divider looks like 0"
                self.report(lineno, col, msg)
        self.generic_visit(node)

def analyze_source(source):
    code = ast.parse(source)
    detector = Division_By_Zero_Detector(source)
    detector.visit(code)
    return detector.errors

def analyze_file(path):
    with open(path, 'r', encoding='utf-8') as f:
        source = f.read()
    return analyze_source(source)
