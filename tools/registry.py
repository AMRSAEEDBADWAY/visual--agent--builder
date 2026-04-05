from builtin_tools import add_numbers, multiply_numbers, reverse_text, word_count, get_max

TOOL_REGISTRY = {
    "add": add_numbers,
    "multiply": multiply_numbers,
    "reverse": reverse_text,
    "count_words": word_count,
    "max_number": get_max
}

def run_tool(tool_name, *args):
    if tool_name in TOOL_REGISTRY:
        return TOOL_REGISTRY[tool_name](*args)
    else:
        return f"Tool {tool_name} not found"


# للتجربة
if __name__ == "__main__":
    print(run_tool("add", 10, 20))          # 30
    print(run_tool("reverse", "مرحبا "))   # "مرحبا " 