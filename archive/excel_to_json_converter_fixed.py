#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Excel to JSON Converter for Cantonese Pronunciation Database
Converts multi-tab Excel pronunciation database to JSON format for easier reuse
Processes all tone categories: 陰平, 陽平, 上聲, 去聲, 入聲
"""

import pandas as pd
import json
from collections import defaultdict
import numpy as np

def convert_excel_to_json(excel_file, output_json_file):
    """Convert multi-tab Excel pronunciation database to JSON format"""
    
    print(f"Reading Excel file: {excel_file}")
    try:
        # Get all sheet names
        xl = pd.ExcelFile(excel_file)
        sheet_names = xl.sheet_names
        print(f"Found {len(sheet_names)} sheets: {sheet_names}")
        
        # Initialize data structures
        char_to_tag = {}  # Simple mapping
        tag_to_chars = defaultdict(list)  # Reverse mapping
        sheet_data = {}  # Sheet-specific data
        
        # Full data structure
        full_data = {
            'metadata': {
                'source_file': excel_file,
                'sheets': sheet_names,
                'total_characters': 0,
                'unique_tags': 0,
                'sheet_stats': {}
            },
            'character_mappings': {},
            'tag_mappings': {},
            'sheet_mappings': {},
            'raw_data': []
        }
        
        # Process each sheet
        total_rows = 0
        for sheet_name in sheet_names:
            print(f"Processing sheet: {sheet_name}")
            df = pd.read_excel(excel_file, sheet_name=sheet_name)
            total_rows += len(df)
            
            # Store sheet-specific stats
            full_data['metadata']['sheet_stats'][sheet_name] = {
                'rows': len(df),
                'columns': list(df.columns),
                'unique_tags': df['tagName'].nunique()
            }
            
            # Store sheet-specific mappings
            sheet_mappings = {}
            sheet_data[sheet_name] = {
                'char_to_tag': {},
                'tag_to_chars': defaultdict(list),
                'raw_data': []
            }
            
            # Process each row in the sheet
            for _, row in df.iterrows():
                char = row['tagVal']
                tag = row['tagName']
                
                # Handle NaN values
                if pd.isna(char) or pd.isna(tag):
                    continue
                
                # Make sure tag is string
                if isinstance(tag, float):
                    tag = str(tag)
                
                # Skip if character already exists in the mapping
                if char in char_to_tag:
                    continue
                
                # Simple mapping (global)
                char_to_tag[char] = tag
                
                # Reverse mapping (global)
                tag_to_chars[tag].append(char)
                
                # Sheet-specific mappings
                sheet_data[sheet_name]['char_to_tag'][char] = tag
                sheet_data[sheet_name]['tag_to_chars'][tag].append(char)
                
                # Store raw data
                entry = {
                    'character': char,
                    'tag_name': tag,
                    'sheet': sheet_name
                }
                sheet_data[sheet_name]['raw_data'].append(entry)
                full_data['raw_data'].append(entry)
                
                # Add sheet-specific mapping
                sheet_mappings[char] = tag
            
            # Store sheet mappings in full data
            full_data['sheet_mappings'][sheet_name] = sheet_mappings
        
        # Update metadata
        full_data['metadata']['total_characters'] = len(char_to_tag)
        full_data['metadata']['unique_tags'] = len(tag_to_chars)
        full_data['metadata']['total_rows'] = total_rows
        
        # Convert defaultdicts to regular dicts for JSON serialization
        full_data['character_mappings'] = char_to_tag
        full_data['tag_mappings'] = {tag: chars for tag, chars in tag_to_chars.items()}
        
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
        print(f"Total sheets: {len(sheet_names)}")
        print(f"Total unique characters: {len(char_to_tag)} (across all sheets)")
        print(f"Total rows in Excel: {total_rows}")
        print(f"Unique tags: {len(tag_to_chars)}")
        
        print(f"\nSheet statistics:")
        for sheet, stats in full_data['metadata']['sheet_stats'].items():
            print(f"  {sheet}: {stats['rows']} rows, {len(sheet_data[sheet]['char_to_tag'])} unique characters")
        
        print(f"\nTags and their character counts:")
        for tag, chars in tag_to_chars.items():
            print(f"  {tag}: {len(chars)} characters")
        
        print(f"\nSample characters for each tag:")
        for tag, chars in tag_to_chars.items():
            try:
                sample_chars = ''.join(chars[:10])
                if len(chars) > 10:
                    sample_chars += f"... (+{len(chars)-10} more)"
                print(f"  {tag}: {sample_chars}")
            except Exception as e:
                print(f"  {tag}: Error displaying samples - {e}")
        
        return full_data, char_to_tag
        
    except Exception as e:
        print(f"Error converting Excel to JSON: {e}")
        import traceback
        traceback.print_exc()
        return None, None

def test_json_loading(json_file):
    """Test loading the JSON file to ensure it works correctly"""
    print(f"\n=== TESTING JSON LOADING ===")
    try:
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        print(f"Successfully loaded JSON file")
        print(f"Metadata: {data['metadata']['total_characters']} characters, {data['metadata']['unique_tags']} tags")
        print(f"Character mappings count: {len(data['character_mappings'])}")
        print(f"Tag mappings count: {len(data['tag_mappings'])}")
        print(f"Sheet mappings count: {len(data['sheet_mappings'])}")
        
        # Test some character lookups across different sheets
        char_mappings = data['character_mappings']
        test_chars = ['呀', '啊', '啞', '吧', '押']  # Characters from different sheets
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
    json_file = "cantonese_pronunciation_db_all_tones.json"
    
    print("Excel to JSON Converter for Cantonese Pronunciation Database (Multi-Tab)")
    print("=" * 75)
    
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
