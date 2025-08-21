#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Excel to JSON Converter for Cantonese Pronunciation Database
Converts the Excel pronunciation database to JSON format for easier reuse
"""

import pandas as pd
import json
from collections import defaultdict

def convert_excel_to_json(excel_file, output_json_file):
    """Convert Excel pronunciation database to JSON format"""
    
    print(f"Reading Excel file: {excel_file}")
    try:
        df = pd.read_excel(excel_file)
        print(f"Loaded {len(df)} rows from Excel")
        print(f"Columns: {list(df.columns)}")
        
        # Create different JSON structures for different use cases
        
        # 1. Simple character to tag mapping (most common use case)
        char_to_tag = {}
        
        # 2. Tag to characters mapping (for reverse lookup)
        tag_to_chars = defaultdict(list)
        
        # 3. Full data with statistics
        full_data = {
            'metadata': {
                'total_characters': len(df),
                'unique_tags': df['tagName'].nunique(),
                'source_file': excel_file
            },
            'character_mappings': {},
            'tag_mappings': {},
            'raw_data': []
        }
        
        # Process each row
        for _, row in df.iterrows():
            char = row['tagVal']
            tag = row['tagName']
            
            # Simple mapping
            char_to_tag[char] = tag
            
            # Reverse mapping
            tag_to_chars[tag].append(char)
            
            # Full data
            full_data['raw_data'].append({
                'character': char,
                'tag_name': tag
            })
        
        # Convert defaultdict to regular dict for JSON serialization
        full_data['character_mappings'] = char_to_tag
        full_data['tag_mappings'] = dict(tag_to_chars)
        
        # Save to JSON
        print(f"\nSaving to JSON file: {output_json_file}")
        with open(output_json_file, 'w', encoding='utf-8') as f:
            json.dump(full_data, f, ensure_ascii=False, indent=2)
        
        # Also create a simple version for quick loading
        simple_output = output_json_file.replace('.json', '_simple.json')
        print(f"Saving simple version to: {simple_output}")
        with open(simple_output, 'w', encoding='utf-8') as f:
            json.dump(char_to_tag, f, ensure_ascii=False, indent=2)
        
        # Print statistics
        print(f"\n=== CONVERSION SUMMARY ===")
        print(f"Total characters: {len(char_to_tag)}")
        print(f"Unique tags: {len(tag_to_chars)}")
        print(f"Tags and their character counts:")
        for tag, chars in tag_to_chars.items():
            print(f"  {tag}: {len(chars)} characters")
        
        print(f"\nSample characters for each tag:")
        for tag, chars in tag_to_chars.items():
            sample_chars = ''.join(chars[:10])
            if len(chars) > 10:
                sample_chars += f"... (+{len(chars)-10} more)"
            print(f"  {tag}: {sample_chars}")
        
        return full_data, char_to_tag
        
    except Exception as e:
        print(f"Error converting Excel to JSON: {e}")
        return None, None

def test_json_loading(json_file):
    """Test loading the JSON file to ensure it works correctly"""
    print(f"\n=== TESTING JSON LOADING ===")
    try:
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        print(f"Successfully loaded JSON file")
        print(f"Metadata: {data['metadata']}")
        print(f"Character mappings count: {len(data['character_mappings'])}")
        print(f"Tag mappings count: {len(data['tag_mappings'])}")
        
        # Test some character lookups
        char_mappings = data['character_mappings']
        test_chars = ['呀', '收', '風', '花']
        print(f"\nTesting character lookups:")
        for char in test_chars:
            tag = char_mappings.get(char, 'NOT_FOUND')
            print(f"  {char} -> {tag}")
        
        return True
    except Exception as e:
        print(f"Error testing JSON loading: {e}")
        return False

if __name__ == "__main__":
    # File paths
    excel_file = "香港中文大學粵語審音字庫 字表.xlsx"
    json_file = "cantonese_pronunciation_db.json"
    
    print("Excel to JSON Converter for Cantonese Pronunciation Database")
    print("=" * 65)
    
    # Convert Excel to JSON
    full_data, simple_data = convert_excel_to_json(excel_file, json_file)
    
    if full_data:
        # Test the JSON file
        test_json_loading(json_file)
        
        print(f"\n=== CONVERSION COMPLETE ===")
        print(f"Files created:")
        print(f"  - {json_file} (full data with metadata)")
        print(f"  - {json_file.replace('.json', '_simple.json')} (simple character->tag mapping)")
        print(f"\nYou can now use these JSON files instead of the Excel file for faster loading!")
    else:
        print("Conversion failed!")
