import os
import json
from mcptools.market_intel.processors.base import BaseProcessor

def test_load_data_and_save_data(tmp_path):
    # Prepare input JSON with data and metadata
    input_data = {
        'data': {'key': 'value'},
        'metadata': {
            'processor': 'TestSource',
            'processed_at': '2025-05-01T12:00:00',
            'collector': 'TestCollector',
            'collected_at': '2025-05-01T11:00:00'
        }
    }
    input_file = tmp_path / 'input.json'
    with open(input_file, 'w', encoding='utf-8') as f:
        json.dump(input_data, f)

    # Initialize processor
    output_dir = tmp_path / 'output'
    processor = BaseProcessor(str(output_dir), verbose=True)

    # Test load_data
    loaded = processor.load_data(str(input_file))
    assert loaded == input_data

    # Test save_data
    saved_path = processor.save_data(loaded['data'], 'out.json', input_metadata=loaded['metadata'])
    assert os.path.exists(saved_path)

    # Verify saved content
    with open(saved_path, 'r', encoding='utf-8') as f:
        saved = json.load(f)
    assert saved['data'] == input_data['data']
    meta = saved['metadata']
    assert meta['processor'] == 'BaseProcessor'
    lineage = meta.get('lineage', {})
    assert lineage.get('previous_processor') == 'TestSource'
    assert lineage.get('source_collector') == 'TestCollector'
    assert lineage.get('source_collected_at') == '2025-05-01T11:00:00' 