import pytest
from logic import analyze_source


error = [
("a = 1 / 0", (1, 8)),
("a /= 0", (1, 5)),

("a = 1 // 0", (1, 9)),
("a //= 0", (1, 6)),

("a = 1 % 0", (1, 8)),
("a %= 0", (1, 5)),

("a = foo() / 0", (1, 12)),

("a = 10 / (5 - 5)", (1, 10)),

("a = 10 / (8 - 2 ** 3)", (1, 10)),

("a = 1 / (5 * (-5) + (250/2) // 5 - 1 + (1 % 2))", (1, 9)),

("a = 1 / (5 * (-5) + (250/2) // 5 - 1 + (1 % 2) / 0)", (1, 49)),

("b = 1 / (a * 0)", (1, 9)),

("b = 1 / (a - a)", (1, 9)),

("""
a  = 0
b = 1 / a
""", (3, 8)),

("""
if 1 / 0:
    a = 3
""", (2, 7))
]


non_error = ["s = a + b/ (b + 0)"]


@pytest.mark.parametrize("code", error)
def test_simple_div_zero(code):
    errors = analyze_source(code[0])
    assert len(errors) > 0
    assert errors[0]['lineno'] == code[1][0] and errors[0]['col'] == code[1][1]


@pytest.mark.parametrize("code", non_error)
def test_simple_not_div_zero(code):
    errors = analyze_source(code)
    assert len(errors) == 0

def test_mul_errors():
    code = """
a = 1 / 0
b = 1 / 0
"""
    errors = analyze_source(code)
    assert len(errors) == 2


def test_print_div_zero():
    code = "print(1 / 0)"
    errors = analyze_source(code)
    assert len(errors) > 0

def test_in_list_div_zero():
    code = "a = [1, 2, 1/0]"
    errors = analyze_source(code)
    assert len(errors) > 0

def test_Usub_var():
    code = """
a = 1
b = a / (a + (-a))
"""
    errors = analyze_source(code)
    assert len(errors) > 0

def test_execution_paths_1():
    code = """
if a:
    c = 1
else:
    c = 0
b = 5 / c
"""
    errors = analyze_source(code)
    assert len(errors) > 0


def test_var1():
    code = """
a = 1
b = 1
c = 1 / (a-b)
"""
    errors = analyze_source(code)
    assert len(errors) > 0

def test_var2():
    code = """
a = b = 1
c = 1 / (a-b)
"""
    errors = analyze_source(code)
    assert len(errors) > 0

def test_var3():
    code = """
a = 3
b = 2
c = 1 / (a-b - 1)
"""
    errors = analyze_source(code)
    assert len(errors) > 0

def test_for_div_zero1():
    code = """
for i in range(0, 10):
    a = 1 / 0"""
    errors = analyze_source(code)
    assert len(errors) > 0


#At work:

def test_execution_paths_2():
    code = """
if a:
    c = 0
else:
    c = 1
b = 5 / c
"""
    errors = analyze_source(code)
    assert len(errors) > 0

def test_if():
    code = """
if a == 0:
    b = 1 / a
    """
    errors = analyze_source(code)
    assert len(errors) > 0

def test_complex_var_exp():
    code = "b = 1 / (a + c - a - c)"
    errors = analyze_source(code)
    assert len(errors) > 0

def test_for_div_zero2():
    code = """
for i in range(0, 10):
    a = 1 / i"""
    errors = analyze_source(code)
    assert len(errors) > 0

def test_bit_op():
    code = "a = 5 / (101 & 10)"
    errors = analyze_source(code)
    assert len(errors) > 0

def test_list():
    code = """
a = [1, 0]
b = 1 / a[1]
"""
    errors = analyze_source(code)
    assert len(errors) > 0

def test_call():
    code = """
def foo():
    return 0
a = 1 / foo()
"""
    errors = analyze_source(code)
    assert len(errors) > 0

def test_list():
    code = """
a = [1, 0]
b = 1 / a[1]
"""
    errors = analyze_source(code)
    assert len(errors) > 0

def test_scope():
    code = """
a = 0
for i in range(5):
    a = 1
b = 1 / a
"""
    errors = analyze_source(code)
    assert len(errors) > 0


#Также нужно добавить работу с классами и +=, -= ...