# ---------------------------------------------------------------------
# python and pyrule tags
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from django import template

VARTYPES = ["internal", "hidden", "str", "mac", "bool", "int"]


def do_var(parser, token) -> VarNode:
    """
    {% var <name> <type> %}
    where type is one of:
        * internal or hidden
    Raises:
        TemplateSyntaxError: if tag syntax or var type is invalid
    """
    try:
        t = token.split_contents()
        if len(t) < 3:
            raise ValueError
    except ValueError as e:
        msg = f"{token.contents.split()[0]} tag requires at least 3 arguments"
        raise template.TemplateSyntaxError(msg) from e
    _tag, name, vartype = t[:3]
    if vartype not in VARTYPES:
        msg = f"Invalid var type '{vartype}'. Acceptable types are: {', '.join(VARTYPES)}"
        raise template.TemplateSyntaxError(msg)
    return VarNode(name, vartype)


def do_python(parser, token) -> PythonNode:
    """
    {% python %}
    ...
    {% endpython %}
    """
    nodelist = parser.parse(("endpython",))
    parser.delete_first_token()
    try:
        return PythonNode(nodelist)
    except SyntaxError as e:
        msg = f"Python syntax error: {e}"
        raise template.TemplateSyntaxError(msg) from e


#
# Renderers
#
class VarNode(template.Node):
    def __init__(self, name, vartype) -> None:
        self.name = name
        self.vartype = vartype

    def render(self, context) -> str:
        return ""


class PythonNode(template.Node):
    def __init__(self, nodelist) -> None:
        py_code = nodelist.render({}).replace("\r", "")
        self.code = compile(py_code, "string", "exec")

    def t_render(self, s) -> None:
        self.output.append(s)

    def t_rendernl(self, s) -> None:
        self.output += [s, "\n"]

    def render(self, context):
        self.output = []
        # Prepare block context
        ctx = {"render": self.t_render, "rendernl": self.t_rendernl, "context": context}
        # Execute block
        exec(self.code, ctx)
        # Render output
        return "".join(self.output)


register = template.Library()
register.tag("var", do_var)
register.tag("python", do_python)
