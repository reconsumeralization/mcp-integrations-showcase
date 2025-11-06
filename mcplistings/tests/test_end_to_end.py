import os
import json
import pytest
from pathlib import Path
from mcptools.market_intel.quick_demo import clean_data, extract_entities, engineer_features, generate_report


def test_quick_demo_end_to_end(tmp_path):
    # Ensure raw sample exists
    raw_file = Path("data/raw/sample_mcp_data_fixed.json")
    assert raw_file.exists(), f"Raw sample file {raw_file} does not exist"

    # Create temp output dirs
    processed_dir = tmp_path / "processed"
    features_dir = tmp_path / "features"
    reports_dir = tmp_path / "reports"
    processed_dir.mkdir()
    features_dir.mkdir()
    reports_dir.mkdir()

    # Run cleaning step
    cleaned_path = clean_data(str(raw_file), str(processed_dir))
    assert os.path.exists(cleaned_path)
    with open(cleaned_path, 'r', encoding='utf-8') as f:
        cleaned = json.load(f)
    assert cleaned["data"]["count"] == 5

    # Run entity extraction
    entities_path = extract_entities(cleaned_path, str(processed_dir))
    assert os.path.exists(entities_path)
    with open(entities_path, 'r', encoding='utf-8') as f:
        entities = json.load(f)
    assert "entities" in entities["data"]

    # Run feature engineering
    features_path = engineer_features(entities_path, str(features_dir))
    assert os.path.exists(features_path)
    with open(features_path, 'r', encoding='utf-8') as f:
        features = json.load(f)
    assert features["data"]["features"]["total_servers"] == 5

    # Generate and verify report
    report_path = generate_report(features_path, str(reports_dir))
    assert os.path.exists(report_path)
    with open(report_path, 'r', encoding='utf-8') as f:
        content = f.read()
    assert "Total servers: 5" in content 