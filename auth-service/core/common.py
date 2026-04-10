import importlib.util
import sys
from pathlib import Path


def load_common_lib():
    package_dir = Path(__file__).resolve().parents[2] / "common-lib"
    spec = importlib.util.spec_from_file_location(
        "common_lib",
        package_dir / "__init__.py",
        submodule_search_locations=[str(package_dir)],
    )
    if spec is None or spec.loader is None:
        raise ImportError("Unable to load common-lib package")

    module = importlib.util.module_from_spec(spec)
    sys.modules["common_lib"] = module
    spec.loader.exec_module(module)
    return module


common_lib = load_common_lib()
