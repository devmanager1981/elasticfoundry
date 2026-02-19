"""
Property-based tests for IngestManager
Feature: elastic-agent-foundry
"""

import pytest
from hypothesis import given, strategies as st, settings
from foundry.ingest_manager import IngestManager


class TestIngestManagerProperties:
    """Property-based tests for IngestManager schema detection"""
    
    @given(st.lists(st.dictionaries(
        keys=st.text(min_size=1, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll'))),
        values=st.one_of(
            st.text(min_size=0, max_size=200),
            st.integers(),
            st.floats(allow_nan=False, allow_infinity=False),
            st.booleans()
        ),
        min_size=1,
        max_size=10
    ), min_size=1, max_size=100))
    @settings(max_examples=100, deadline=None)
    def test_property_schema_detection_confidence(self, dataset):
        """
        Feature: elastic-agent-foundry, Property 17: Schema Detection Confidence
        
        For any field in an uploaded dataset, if the confidence score for semantic_text 
        detection is below 0.7, the system must default to keyword type for safety.
        
        Validates: Requirements 9.2
        """
        manager = IngestManager()
        
        # Detect schema
        result = manager.detect_schema(dataset)
        
        # Verify result structure
        assert "mappings" in result
        assert "schema_analysis" in result
        assert "properties" in result["mappings"]
        
        # Check confidence threshold enforcement
        for field_name, analysis in result["schema_analysis"].items():
            detected_type = analysis["detected_type"]
            confidence = analysis["confidence_score"]
            
            # Property: If confidence < 0.7 and field is text-like, must not be semantic_text
            if confidence < 0.7:
                assert detected_type != "semantic_text", \
                    f"Field '{field_name}' has confidence {confidence} < 0.7 but was assigned semantic_text"
            
            # Confidence score must be between 0 and 1
            assert 0.0 <= confidence <= 1.0, \
                f"Confidence score {confidence} for field '{field_name}' is out of range [0.0, 1.0]"
    
    @given(st.lists(st.dictionaries(
        keys=st.just("text_field"),
        values=st.text(min_size=100, max_size=500, alphabet=st.characters(blacklist_categories=('Cc', 'Cs'))),  # Long varied text
        min_size=1
    ), min_size=10, max_size=50))
    @settings(max_examples=100, deadline=None)
    def test_property_long_text_gets_high_confidence(self, dataset):
        """
        Property: For any dataset with long text fields (>100 chars) and reasonable uniqueness,
        confidence for semantic_text should be high (>= 0.7)
        """
        manager = IngestManager()
        result = manager.detect_schema(dataset)
        
        if "text_field" in result["schema_analysis"]:
            analysis = result["schema_analysis"]["text_field"]
            confidence = analysis["confidence_score"]
            
            # Calculate uniqueness ratio
            values = [str(d.get("text_field", "")) for d in dataset]
            unique_ratio = len(set(values)) / len(values) if values else 0
            
            # Long text with reasonable uniqueness should have high confidence
            # If all values are identical (uniqueness = 0.1), it's okay to have lower confidence
            if unique_ratio > 0.3:  # Reasonable variety
                assert confidence >= 0.7, \
                    f"Long text field with uniqueness {unique_ratio} has low confidence {confidence}, expected >= 0.7"
    
    @given(st.lists(st.dictionaries(
        keys=st.just("id_field"),
        values=st.integers(min_value=1, max_value=1000),
        min_size=1
    ), min_size=10, max_size=50))
    @settings(max_examples=100, deadline=None)
    def test_property_numeric_fields_detected_correctly(self, dataset):
        """
        Property: For any dataset with numeric fields, 
        the detected type should be numeric (long, double), not semantic_text
        """
        manager = IngestManager()
        result = manager.detect_schema(dataset)
        
        if "id_field" in result["schema_analysis"]:
            analysis = result["schema_analysis"]["id_field"]
            detected_type = analysis["detected_type"]
            
            # Numeric fields should never be semantic_text
            assert detected_type in ["long", "double", "integer"], \
                f"Numeric field detected as {detected_type}, expected numeric type"
    
    @given(st.lists(st.dictionaries(
        keys=st.text(min_size=1, max_size=20),
        values=st.text(min_size=0, max_size=50),
        min_size=1,
        max_size=5
    ), min_size=1, max_size=100))
    @settings(max_examples=100, deadline=None)
    def test_property_schema_detection_idempotence(self, dataset):
        """
        Property: For any dataset, calling detect_schema multiple times 
        should return the same results (idempotent operation)
        """
        manager = IngestManager()
        
        result1 = manager.detect_schema(dataset)
        result2 = manager.detect_schema(dataset)
        
        # Results should be identical
        assert result1["mappings"] == result2["mappings"], \
            "Schema detection is not idempotent - mappings differ"
        
        # Confidence scores should be identical
        for field_name in result1["schema_analysis"]:
            if field_name in result2["schema_analysis"]:
                conf1 = result1["schema_analysis"][field_name]["confidence_score"]
                conf2 = result2["schema_analysis"][field_name]["confidence_score"]
                assert conf1 == conf2, \
                    f"Confidence scores differ for field '{field_name}': {conf1} vs {conf2}"
    
    def test_property_empty_dataset_handling(self):
        """
        Property: For an empty dataset, schema detection should return 
        empty mappings without errors
        """
        manager = IngestManager()
        result = manager.detect_schema([])
        
        assert result["mappings"] == {"properties": {}}, \
            "Empty dataset should return empty mappings"
    
    @given(st.lists(st.dictionaries(
        keys=st.text(min_size=1, max_size=20),
        values=st.none(),
        min_size=1,
        max_size=5
    ), min_size=10, max_size=50))
    @settings(max_examples=100, deadline=None)
    def test_property_null_values_handling(self, dataset):
        """
        Property: For any dataset with null values, 
        schema detection should handle them gracefully without errors
        """
        manager = IngestManager()
        
        # Should not raise exception
        result = manager.detect_schema(dataset)
        
        assert "mappings" in result
        assert "schema_analysis" in result
