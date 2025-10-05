def append_file(content: str):
    """Append content to a file named 'output.txt'."""
    with open("/mnt/c/Users/cck20/coding_agent/albert/output.txt", "a") as f:
        f.write(content + "\n")

def read_file() -> str:
    """Read and return the content of 'output.txt'."""
    try:
        with open("/mnt/c/Users/cck20/coding_agent/albert/output.txt", "r") as f:
            return f.read()
    except FileNotFoundError:
        return "File not found. Please create the file first."