"""Tests for StyleExtractionTool protocol implementation."""

import pytest
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch
import tempfile
import os

from style_extraction import StyleExtractionTool, StyleProfile, StyleExtractionError
from amplifier_core import ToolResult


@pytest.fixture
def tool():
    """Create tool instance for testing."""
    return StyleExtractionTool()


@pytest.fixture
def mock_style_profile():
    """Mock StyleProfile for testing."""
    return StyleProfile(
        tone="conversational",
        vocabulary_level="moderate",
        sentence_structure="short and direct",
        paragraph_length="medium",
        voice="active",
        common_phrases=["in practice", "for example"],
        writing_patterns=["problem-solution", "example-driven"],
        examples=["Clear communication matters.", "Let's dive in."]
    )


@pytest.fixture
def temp_samples_dir():
    """Create temporary directory with sample markdown files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        samples_dir = Path(tmpdir)
        
        # Create sample markdown files
        (samples_dir / "sample1.md").write_text("# Sample 1\n\nThis is a sample writing. " * 100)
        (samples_dir / "sample2.md").write_text("# Sample 2\n\nAnother writing sample. " * 100)
        (samples_dir / "sample3.md").write_text("# Sample 3\n\nYet another sample. " * 100)
        
        yield samples_dir


@pytest.fixture
def temp_empty_dir():
    """Create temporary empty directory."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def temp_small_files_dir():
    """Create temporary directory with small files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        samples_dir = Path(tmpdir)
        
        # Create files that are too small
        (samples_dir / "small1.md").write_text("# Small\n\nToo short.")
        (samples_dir / "small2.md").write_text("# Tiny\n\nAlso short.")
        
        yield samples_dir


class TestToolProtocol:
    """Test Tool protocol implementation."""
    
    def test_tool_has_name_property(self, tool):
        """Tool should have name property."""
        assert hasattr(tool, "name")
        assert tool.name == "style-extraction"
    
    def test_tool_has_description_property(self, tool):
        """Tool should have description property."""
        assert hasattr(tool, "description")
        assert isinstance(tool.description, str)
        assert len(tool.description) > 0
        assert "style" in tool.description.lower()
    
    def test_tool_has_execute_method(self, tool):
        """Tool should have execute method."""
        assert hasattr(tool, "execute")
        assert callable(tool.execute)


class TestExtractStyleOperation:
    """Test extract_style operation."""
    
    @pytest.mark.asyncio
    async def test_extract_style_success(self, tool, mock_style_profile):
        """Test successful style extraction."""
        with patch.object(
            tool._extractor,
            "extract_style",
            return_value=mock_style_profile
        ):
            result = await tool.execute({
                "operation": "extract_style",
                "samples_dir": "~/writings"
            })
            
            assert isinstance(result, ToolResult)
            assert result.success is True
            assert result.output["success"] is True
            assert "profile" in result.output
            assert "prompt_text" in result.output
            assert result.output["profile"]["tone"] == "conversational"
            assert result.output["profile"]["vocabulary_level"] == "moderate"
    
    @pytest.mark.asyncio
    async def test_extract_style_failure(self, tool):
        """Test failed style extraction."""
        with patch.object(
            tool._extractor,
            "extract_style",
            side_effect=StyleExtractionError("No samples found")
        ):
            result = await tool.execute({
                "operation": "extract_style",
                "samples_dir": "~/empty"
            })
            
            assert isinstance(result, ToolResult)
            assert result.success is False
            assert "No samples found" in result.error["message"]
            assert result.error["type"] == "StyleExtractionError"
    
    @pytest.mark.asyncio
    async def test_extract_style_missing_samples_dir(self, tool):
        """Test extract_style with missing samples_dir."""
        result = await tool.execute({
            "operation": "extract_style"
        })
        
        assert result.success is False
        assert "samples_dir" in result.error["message"].lower()
    
    @pytest.mark.asyncio
    async def test_extract_style_with_optional_params(self, tool, mock_style_profile):
        """Test extract_style with optional parameters."""
        with patch.object(
            tool._extractor,
            "extract_style",
            return_value=mock_style_profile
        ):
            result = await tool.execute({
                "operation": "extract_style",
                "samples_dir": "~/writings",
                "min_samples": 2,
                "max_samples": 10
            })
            
            assert result.success is True
            assert result.output["profile"]["tone"] == "conversational"
    
    @pytest.mark.asyncio
    async def test_extract_style_path_expansion(self, tool, mock_style_profile):
        """Test that paths are expanded (~ and env vars)."""
        with patch.object(
            tool._extractor,
            "extract_style",
            return_value=mock_style_profile
        ) as mock_extract:
            await tool.execute({
                "operation": "extract_style",
                "samples_dir": "~/writings"
            })
            
            # Verify that extract_style was called with expanded path
            mock_extract.assert_called_once()
            call_args = mock_extract.call_args[0]
            assert isinstance(call_args[0], Path)
    
    @pytest.mark.asyncio
    async def test_extract_style_prompt_text_generation(self, tool, mock_style_profile):
        """Test that prompt_text is generated correctly."""
        with patch.object(
            tool._extractor,
            "extract_style",
            return_value=mock_style_profile
        ):
            result = await tool.execute({
                "operation": "extract_style",
                "samples_dir": "~/writings"
            })
            
            assert result.success is True
            prompt_text = result.output["prompt_text"]
            assert "conversational tone" in prompt_text
            assert "moderate vocabulary" in prompt_text
            assert "short and direct" in prompt_text


class TestValidateSamplesOperation:
    """Test validate_samples operation."""
    
    @pytest.mark.asyncio
    async def test_validate_samples_success(self, tool, temp_samples_dir):
        """Test successful sample validation."""
        result = await tool.execute({
            "operation": "validate_samples",
            "samples_dir": str(temp_samples_dir)
        })
        
        assert isinstance(result, ToolResult)
        assert result.success is True
        assert result.output["valid"] is True
        assert result.output["total_files"] == 3
        assert result.output["valid_files"] == 3
        assert result.output["small_files"] == 0
        assert result.output["min_length"] == 500
    
    @pytest.mark.asyncio
    async def test_validate_samples_with_small_files(self, tool, temp_small_files_dir):
        """Test validation with files that are too small."""
        result = await tool.execute({
            "operation": "validate_samples",
            "samples_dir": str(temp_small_files_dir),
            "min_length": 100
        })
        
        # Files are ~30 chars, so even with min_length=100 they're too small
        assert result.success is False
        assert "No suitable samples found" in result.error["message"]
    
    @pytest.mark.asyncio
    async def test_validate_samples_empty_directory(self, tool, temp_empty_dir):
        """Test validation with empty directory."""
        result = await tool.execute({
            "operation": "validate_samples",
            "samples_dir": str(temp_empty_dir)
        })
        
        assert result.success is False
        assert "No markdown files found" in result.error["message"]
    
    @pytest.mark.asyncio
    async def test_validate_samples_nonexistent_directory(self, tool):
        """Test validation with non-existent directory."""
        result = await tool.execute({
            "operation": "validate_samples",
            "samples_dir": "/nonexistent/path/to/samples"
        })
        
        assert result.success is False
        assert "does not exist" in result.error["message"].lower()
    
    @pytest.mark.asyncio
    async def test_validate_samples_file_instead_of_directory(self, tool, temp_samples_dir):
        """Test validation when path points to a file, not a directory."""
        file_path = temp_samples_dir / "sample1.md"
        
        result = await tool.execute({
            "operation": "validate_samples",
            "samples_dir": str(file_path)
        })
        
        assert result.success is False
        assert "not a directory" in result.error["message"].lower()
    
    @pytest.mark.asyncio
    async def test_validate_samples_missing_samples_dir(self, tool):
        """Test validate_samples with missing samples_dir."""
        result = await tool.execute({
            "operation": "validate_samples"
        })
        
        assert result.success is False
        assert "samples_dir" in result.error["message"].lower()
    
    @pytest.mark.asyncio
    async def test_validate_samples_custom_min_length(self, tool, temp_samples_dir):
        """Test validation with custom min_length."""
        result = await tool.execute({
            "operation": "validate_samples",
            "samples_dir": str(temp_samples_dir),
            "min_length": 1000
        })
        
        assert result.success is True
        assert result.output["min_length"] == 1000
    
    @pytest.mark.asyncio
    async def test_validate_samples_path_expansion(self, tool):
        """Test that paths are expanded (~ and env vars)."""
        # Create a temp dir and set HOME to it for testing
        with tempfile.TemporaryDirectory() as tmpdir:
            writings_dir = Path(tmpdir) / "writings"
            writings_dir.mkdir()
            (writings_dir / "sample.md").write_text("# Test\n\n" + "Content. " * 100)
            
            # Temporarily change HOME
            old_home = os.environ.get("HOME")
            try:
                os.environ["HOME"] = tmpdir
                result = await tool.execute({
                    "operation": "validate_samples",
                    "samples_dir": "~/writings"
                })
                
                assert result.success is True
            finally:
                if old_home:
                    os.environ["HOME"] = old_home


class TestOperationRouting:
    """Test operation routing and error handling."""
    
    @pytest.mark.asyncio
    async def test_missing_operation(self, tool):
        """Test execute with missing operation field."""
        result = await tool.execute({
            "samples_dir": "~/writings"
        })
        
        assert result.success is False
        assert "operation" in result.error["message"].lower()
        assert "valid_operations" in result.error
        assert "extract_style" in result.error["valid_operations"]
        assert "validate_samples" in result.error["valid_operations"]
    
    @pytest.mark.asyncio
    async def test_unknown_operation(self, tool):
        """Test execute with unknown operation."""
        result = await tool.execute({
            "operation": "unknown_op"
        })
        
        assert result.success is False
        assert "unknown operation" in result.error["message"].lower()
        assert "valid_operations" in result.error
    
    @pytest.mark.asyncio
    async def test_exception_handling(self, tool):
        """Test that exceptions are caught and returned as ToolResult errors."""
        with patch.object(
            tool._extractor,
            "extract_style",
            side_effect=RuntimeError("Test error")
        ):
            result = await tool.execute({
                "operation": "extract_style",
                "samples_dir": "~/writings"
            })
            
            assert result.success is False
            assert "Test error" in result.error["message"]
            assert result.error["type"] == "RuntimeError"


class TestLibraryBackwardCompatibility:
    """Test that library usage still works."""
    
    @pytest.mark.asyncio
    async def test_library_import(self):
        """Test that StyleExtractor can still be imported directly."""
        from style_extraction import StyleExtractor
        
        extractor = StyleExtractor()
        assert extractor is not None
    
    @pytest.mark.asyncio
    async def test_style_profile_import(self):
        """Test that StyleProfile can be imported directly."""
        from style_extraction import StyleProfile
        
        profile = StyleProfile(
            tone="formal",
            vocabulary_level="advanced",
            sentence_structure="complex",
            paragraph_length="long",
            voice="passive",
            common_phrases=["therefore", "consequently"],
            writing_patterns=["academic"],
            examples=["Research indicates that..."]
        )
        assert profile.tone == "formal"
    
    @pytest.mark.asyncio
    async def test_style_extraction_error_import(self):
        """Test that StyleExtractionError can be imported directly."""
        from style_extraction import StyleExtractionError
        
        error = StyleExtractionError("Test error")
        assert isinstance(error, Exception)
    
    @pytest.mark.asyncio
    async def test_tool_wraps_extractor(self, tool):
        """Test that tool uses StyleExtractor internally."""
        from style_extraction import StyleExtractor
        
        assert isinstance(tool._extractor, StyleExtractor)
    
    @pytest.mark.asyncio
    async def test_style_profile_to_prompt_text(self):
        """Test that StyleProfile.to_prompt_text() works."""
        from style_extraction import StyleProfile
        
        profile = StyleProfile(
            tone="conversational",
            vocabulary_level="moderate",
            sentence_structure="varied",
            paragraph_length="medium",
            voice="active",
            common_phrases=["let's explore", "in practice"],
            writing_patterns=["storytelling"],
            examples=["This is how it works."]
        )
        
        prompt_text = profile.to_prompt_text()
        assert "conversational tone" in prompt_text
        assert "moderate vocabulary" in prompt_text
        assert "let's explore" in prompt_text
        assert "storytelling" in prompt_text


class TestIntegration:
    """Integration tests combining multiple features."""
    
    @pytest.mark.asyncio
    async def test_full_workflow_validate_then_extract(self, tool, temp_samples_dir, mock_style_profile):
        """Test full workflow: validate samples, then extract style."""
        # First validate
        validation = await tool.execute({
            "operation": "validate_samples",
            "samples_dir": str(temp_samples_dir)
        })
        
        assert validation.success is True
        assert validation.output["valid_files"] >= 3
        
        # Then extract
        with patch.object(
            tool._extractor,
            "extract_style",
            return_value=mock_style_profile
        ):
            extraction = await tool.execute({
                "operation": "extract_style",
                "samples_dir": str(temp_samples_dir)
            })
            
            assert extraction.success is True
            assert extraction.output["profile"]["tone"] == "conversational"
