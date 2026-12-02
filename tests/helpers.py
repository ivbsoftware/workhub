import importlib.machinery
import importlib.util
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_cli():
    path = os.path.join(ROOT, "bin", "workhub")
    loader = importlib.machinery.SourceFileLoader("workhub_cli", path)
    spec = importlib.util.spec_from_loader("workhub_cli", loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod
