#!/usr/bin/env python3
"""Verify tool module structure without runtime dependencies."""

import ast
import sys
from pathlib import Path


def verify_file_exists(path: Path, description: str) -> bool:
    """Check if a file exists."""
    if path.exists():
        print(f"✓ {description}: {path}")
        return True
    else:
        print(f"✗ Missing {description}: {path}")
        return False


def verify_python_syntax(path: Path) -> bool:
    """Check if Python file has valid syntax."""
    try:
        ast.parse(path.read_text())
        return True
    except SyntaxError as e:
        print(f"  ✗ Syntax error in {path}: {e}")
        return False


def verify_class_exists(path: Path, class_name: str) -> bool:
    """Check if a Python file defines a specific class."""
    try:
        tree = ast.parse(path.read_text())
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef) and node.name == class_name:
                return True
        print(f"  ✗ Class {class_name} not found in {path}")
        return False
    except Exception as e:
        print(f"  ✗ Error parsing {path}: {e}")
        return False


def verify_tool_protocol(path: Path) -> bool:
    """Verify tool implements the protocol."""
    try:
        tree = ast.parse(path.read_text())
        
        # Find ImageGenerationTool class
        tool_class = None
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef) and node.name == "ImageGenerationTool":
                tool_class = node
                break
        
        if not tool_class:
            print(f"  ✗ ImageGenerationTool class not found")
            return False
        
        # Check for required methods/properties
        methods = {item.name for item in tool_class.body if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))}
        required = {"name", "description", "execute"}
        
        missing = required - methods
        if missing:
            print(f"  ✗ Missing protocol methods: {missing}")
            return False
        
        print(f"  ✓ Tool protocol implemented: name, description, execute")
        return True
        
    except Exception as e:
        print(f"  ✗ Error verifying protocol: {e}")
        return False


def verify_entry_point(pyproject_path: Path) -> bool:
    """Verify entry point is configured in pyproject.toml."""
    content = pyproject_path.read_text()
    if '[project.entry-points."amplifier.tool"]' in content:
        if 'image-generation' in content:
            print(f"  ✓ Entry point configured: image-generation")
            return True
        else:
            print(f"  ✗ Entry point name missing")
            return False
    else:
        print(f"  ✗ Entry point section missing")
        return False


def main():
    """Run verification."""
    print("=" * 60)
    print("Image Generation Tool Module Structure Verification")
    print("=" * 60)
    print()
    
    root = Path(__file__).parent
    checks_passed = 0
    checks_total = 0
    
    # Check directory structure
    print("1. Directory Structure")
    print("-" * 60)
    
    files_to_check = [
        (root / "pyproject.toml", "pyproject.toml"),
        (root / "README.md", "README.md"),
        (root / "image_generation" / "__init__.py", "image_generation/__init__.py"),
        (root / "image_generation" / "generator.py", "image_generation/generator.py"),
        (root / "image_generation" / "clients.py", "image_generation/clients.py"),
        (root / "image_generation" / "models.py", "image_generation/models.py"),
        (root / "image_generation" / "protocol.py", "image_generation/protocol.py"),
        (root / "image_generation" / "tool.py", "image_generation/tool.py"),
        (root / "tests" / "__init__.py", "tests/__init__.py"),
        (root / "tests" / "test_tool.py", "tests/test_tool.py"),
    ]
    
    for path, description in files_to_check:
        checks_total += 1
        if verify_file_exists(path, description):
            checks_passed += 1
    
    print()
    
    # Check Python syntax
    print("2. Python Syntax Validation")
    print("-" * 60)
    
    python_files = [
        root / "image_generation" / "__init__.py",
        root / "image_generation" / "generator.py",
        root / "image_generation" / "clients.py",
        root / "image_generation" / "models.py",
        root / "image_generation" / "protocol.py",
        root / "image_generation" / "tool.py",
        root / "tests" / "test_tool.py",
    ]
    
    for path in python_files:
        checks_total += 1
        if path.exists() and verify_python_syntax(path):
            print(f"✓ Valid syntax: {path.relative_to(root)}")
            checks_passed += 1
    
    print()
    
    # Check library classes exist
    print("3. Library Classes")
    print("-" * 60)
    
    class_checks = [
        (root / "image_generation" / "generator.py", "ImageGenerator"),
        (root / "image_generation" / "clients.py", "ImagenClient"),
        (root / "image_generation" / "clients.py", "DalleClient"),
        (root / "image_generation" / "clients.py", "GptImageClient"),
        (root / "image_generation" / "tool.py", "ImageGenerationTool"),
    ]
    
    for path, class_name in class_checks:
        checks_total += 1
        if path.exists() and verify_class_exists(path, class_name):
            print(f"✓ Class exists: {class_name}")
            checks_passed += 1
    
    print()
    
    # Check tool protocol implementation
    print("4. Tool Protocol Implementation")
    print("-" * 60)
    
    checks_total += 1
    if (root / "image_generation" / "tool.py").exists():
        if verify_tool_protocol(root / "image_generation" / "tool.py"):
            checks_passed += 1
    
    print()
    
    # Check entry point configuration
    print("5. Entry Point Configuration")
    print("-" * 60)
    
    checks_total += 1
    if (root / "pyproject.toml").exists():
        if verify_entry_point(root / "pyproject.toml"):
            checks_passed += 1
    
    print()
    
    # Summary
    print("=" * 60)
    print(f"Verification Summary: {checks_passed}/{checks_total} checks passed")
    print("=" * 60)
    
    if checks_passed == checks_total:
        print()
        print("✓ Module structure is valid!")
        print()
        print("Next steps:")
        print("1. Install dependencies: cd <module-dir> && uv sync --dev")
        print("2. Run tests: uv run pytest")
        print("3. Use as library: from image_generation import ImageGenerator")
        print("4. Use as tool: from image_generation import ImageGenerationTool")
        return 0
    else:
        print()
        print("✗ Module structure has issues - see failures above")
        return 1


if __name__ == "__main__":
    sys.exit(main())
