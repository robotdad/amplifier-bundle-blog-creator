#!/usr/bin/env python3
"""
Validation script for amplifier-bundle-blog-creator
Tests structure, syntax, and cross-references without requiring Amplifier runtime
"""
import os
import sys
import re
from pathlib import Path
from typing import List, Tuple

class BundleValidator:
    def __init__(self, bundle_root: Path):
        self.root = bundle_root
        self.errors = []
        self.warnings = []
        self.passed = []
        
    def error(self, msg: str):
        self.errors.append(f"❌ {msg}")
        
    def warning(self, msg: str):
        self.warnings.append(f"⚠️  {msg}")
        
    def passed_check(self, msg: str):
        self.passed.append(f"✅ {msg}")
        
    def validate_file_exists(self, path: str, description: str):
        """Check if a file exists"""
        full_path = self.root / path
        if full_path.exists():
            self.passed_check(f"{description} exists: {path}")
            return True
        else:
            self.error(f"{description} missing: {path}")
            return False
            
    def validate_python_syntax(self, path: str):
        """Check if Python file has valid syntax"""
        full_path = self.root / path
        if not full_path.exists():
            return False
            
        try:
            with open(full_path) as f:
                compile(f.read(), str(full_path), 'exec')
            self.passed_check(f"Valid Python syntax: {path}")
            return True
        except SyntaxError as e:
            self.error(f"Python syntax error in {path}: {e}")
            return False
            
    def validate_yaml_structure(self, path: str):
        """Basic YAML structure validation (indentation, basic syntax)"""
        full_path = self.root / path
        if not full_path.exists():
            return False
            
        try:
            with open(full_path) as f:
                content = f.read()
                
            # Basic checks
            lines = content.split('\n')
            for i, line in enumerate(lines, 1):
                # Check for tabs (YAML requires spaces)
                if '\t' in line:
                    self.error(f"{path}:{i} - YAML should use spaces, not tabs")
                    return False
                    
                # Check for basic structural issues
                if line.strip().startswith('-') and ':' in line:
                    # List item with mapping
                    if not re.match(r'^\s*-\s+\w+:', line):
                        self.warning(f"{path}:{i} - Unusual list/mapping syntax")
                        
            self.passed_check(f"Valid YAML structure: {path}")
            return True
        except Exception as e:
            self.error(f"YAML validation error in {path}: {e}")
            return False
            
    def validate_markdown_links(self, path: str):
        """Check markdown for broken internal references"""
        full_path = self.root / path
        if not full_path.exists():
            return False
            
        try:
            with open(full_path) as f:
                content = f.read()
                
            # Find @-mentions like @blog-creator:context/file.md
            mentions = re.findall(r'@[\w-]+:[\w/.-]+', content)
            for mention in mentions:
                # Extract path after colon
                parts = mention.split(':', 1)
                if len(parts) == 2:
                    bundle_name, rel_path = parts
                    if bundle_name == '@blog-creator':
                        # Check if file exists
                        check_path = self.root / rel_path.lstrip('/')
                        if not check_path.exists():
                            self.warning(f"{path} references non-existent file: {rel_path}")
                            
            self.passed_check(f"Markdown links validated: {path}")
            return True
        except Exception as e:
            self.error(f"Markdown validation error in {path}: {e}")
            return False
            
    def run(self):
        """Run all validation checks"""
        print("🔍 Validating amplifier-bundle-blog-creator\n")
        
        # 1. Core bundle files
        print("📦 Bundle Structure")
        self.validate_file_exists("bundle.md", "Bundle definition")
        self.validate_file_exists("behaviors/blog-creator.yaml", "Behavior definition")
        self.validate_file_exists("context/blog-creator-instructions.md", "Context instructions")
        self.validate_file_exists("recipes/create-blog-post.yaml", "Recipe workflow")
        self.validate_file_exists(".amplifier/settings.yaml", "Settings example")
        self.validate_file_exists("README.md", "README")
        self.validate_file_exists("LICENSE", "LICENSE")
        print()
        
        # 2. Agents
        print("🤖 Agents")
        agents = [
            "agents/style-analyzer.md",
            "agents/content-drafter.md",
            "agents/content-reviewer.md",
            "agents/illustrator.md"
        ]
        for agent in agents:
            if self.validate_file_exists(agent, "Agent"):
                self.validate_markdown_links(agent)
        print()
        
        # 3. YAML syntax
        print("📝 YAML Validation")
        self.validate_yaml_structure("behaviors/blog-creator.yaml")
        self.validate_yaml_structure("recipes/create-blog-post.yaml")
        self.validate_yaml_structure(".amplifier/settings.yaml")
        print()
        
        # 4. Tool modules
        print("🛠️  Tool Modules")
        
        # image-generation
        img_files = [
            "modules/tool-image-generation/image_generation/__init__.py",
            "modules/tool-image-generation/image_generation/tool.py",
            "modules/tool-image-generation/image_generation/generator.py",
            "modules/tool-image-generation/image_generation/clients.py",
            "modules/tool-image-generation/image_generation/models.py",
            "modules/tool-image-generation/pyproject.toml",
        ]
        for f in img_files:
            if self.validate_file_exists(f, "Image gen file"):
                if f.endswith('.py'):
                    self.validate_python_syntax(f)
                    
        # style-extraction
        style_files = [
            "modules/tool-style-extraction/style_extraction/__init__.py",
            "modules/tool-style-extraction/style_extraction/tool.py",
            "modules/tool-style-extraction/style_extraction/extractor.py",
            "modules/tool-style-extraction/style_extraction/models.py",
            "modules/tool-style-extraction/pyproject.toml",
        ]
        for f in style_files:
            if self.validate_file_exists(f, "Style extraction file"):
                if f.endswith('.py'):
                    self.validate_python_syntax(f)
                    
        # markdown-utils
        md_files = [
            "modules/markdown-utils/__init__.py",
            "modules/markdown-utils/metadata.py",
            "modules/markdown-utils/parser.py",
            "modules/markdown-utils/updater.py",
            "modules/markdown-utils/models.py",
        ]
        for f in md_files:
            if self.validate_file_exists(f, "Markdown utils file"):
                if f.endswith('.py'):
                    self.validate_python_syntax(f)
        print()
        
        # 5. Test fixtures
        print("🧪 Test Fixtures")
        self.validate_file_exists("test-fixtures/writing-samples/sample1.md", "Sample 1")
        self.validate_file_exists("test-fixtures/writing-samples/sample2.md", "Sample 2")
        self.validate_file_exists("test-fixtures/writing-samples/sample3.md", "Sample 3")
        self.validate_file_exists("test-fixtures/idea-notes.md", "Idea notes")
        print()
        
        # Summary
        print("\n" + "="*60)
        print("📊 VALIDATION SUMMARY")
        print("="*60)
        print(f"✅ Passed: {len(self.passed)}")
        print(f"⚠️  Warnings: {len(self.warnings)}")
        print(f"❌ Errors: {len(self.errors)}")
        print()
        
        if self.errors:
            print("❌ ERRORS:")
            for error in self.errors:
                print(f"  {error}")
            print()
            
        if self.warnings:
            print("⚠️  WARNINGS:")
            for warning in self.warnings:
                print(f"  {warning}")
            print()
            
        if not self.errors:
            print("✅ Bundle structure is valid!")
            print("\n⚠️  Note: Runtime testing requires:")
            print("   - Amplifier CLI installed")
            print("   - amplifier-core package")
            print("   - API keys (ANTHROPIC_API_KEY, etc.)")
            print("   - Tool module dependencies (uv sync)")
            return 0
        else:
            print("❌ Validation failed - fix errors above")
            return 1

if __name__ == "__main__":
    bundle_root = Path(__file__).parent
    validator = BundleValidator(bundle_root)
    sys.exit(validator.run())
