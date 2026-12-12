from setuptools import setup
from pybind11.setup_helpers import Pybind11Extension

setup(
    name="smartpark_core",
    version="1.0",
    ext_modules=[
        Pybind11Extension(
            "smartpark_core",
            ["bindings.cpp"],
            cxx_std=17
        )
    ]
)