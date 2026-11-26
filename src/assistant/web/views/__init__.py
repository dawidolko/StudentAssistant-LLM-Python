"""
Views of the web app, one module per sidebar entry. Each build(assistant, translator) function draws its view inside
a column with the id view-<name>; the sidebar shows one column at a time.
"""

NAMES = ("ask", "image", "batch", "chat", "knowledge", "evaluation")
