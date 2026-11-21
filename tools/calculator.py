
import ast
import operator


# Allowed mathematical operations
OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


def calculate(expression: str):

    try:
        # Convert the expression into a syntax tree
        tree = ast.parse(expression, mode="eval")

        # Evaluate only permitted mathematical operations
        def evaluate(node):

            if isinstance(node, ast.Expression):
                return evaluate(node.body)

            elif isinstance(node, ast.Constant):
                if type(node.value) not in (int, float):
                    raise ValueError("Only numbers are allowed")
                return node.value

            elif isinstance(node, ast.BinOp):
                operation = OPERATORS.get(type(node.op))

                if operation is None:
                    raise ValueError("Operation not allowed")

                left = evaluate(node.left)
                right = evaluate(node.right)

                # Prevent excessively large exponent calculations
                if isinstance(node.op, ast.Pow):
                    if abs(right) > 10:
                        raise ValueError("Exponent too large")

                return operation(left, right)

            elif isinstance(node, ast.UnaryOp):
                operation = OPERATORS.get(type(node.op))

                if operation is None:
                    raise ValueError("Operation not allowed")

                return operation(evaluate(node.operand))

            else:
                raise ValueError("Invalid mathematical expression")

        result = evaluate(tree)

        if isinstance(result, float):
            if not __import__("math").isfinite(result):
                raise ValueError("Result is not finite")

        return result

    except ZeroDivisionError:
        return "Error: Division by zero"

    except Exception as e:
        return f"Calculation error: {e}"
