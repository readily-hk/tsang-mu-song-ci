#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Song Ci Character to Tag Name Processor (JSON Version)
Reads Song Ci poems from JSON format and maps each character to its tag name using pronunciation database
"""

import pandas as pd
import json
import re
from collections import defaultdict

def load_pronunciation_db(excel_file):
    """Load the pronunciation database from Excel file"""
    try:
        df = pd.read_excel(excel_file)
        # Create a mapping from character to tag name
        char_to_tag = {}
        for _, row in df.iterrows():
            char = row['tagVal']
            tag = row['tagName']
            char_to_tag[char] = tag
        return char_to_tag
    except Exception as e:
        print(f"Error loading pronunciation database: {e}")
        return {}

def parse_ci_json(json_file):
    """Parse the ci.json file to extract poem content"""
    poems = []
    try:
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        for i, poem_obj in enumerate(data):
            # Each object has "玉蝴蝶" as key and the first poem as key, second poem as value
            for key, value in poem_obj.items():
                if key == "玉蝴蝶":
                    continue  # Skip the title field
                
                # key is the first poem, value is the second poem
                poem1 = key
                poem2 = value
                
                # Clean HTML tags
                poem1_clean = re.sub(r'<[^>]+>', '', poem1)
                poem2_clean = re.sub(r'<[^>]+>', '', poem2)
                
                poems.append({
                    'poem_number': len(poems) + 1,
                    'first_part': poem1_clean,
                    'second_part': poem2_clean,
                    'full_content': poem1_clean + poem2_clean
                })
                break  # Only process the first non-title key-value pair
                
    except Exception as e:
        print(f"Error reading ci.json file: {e}")
    
    return poems

def extract_chinese_chars(text):
    """Extract Chinese characters from text, excluding punctuation"""
    # Match Chinese characters (CJK Unified Ideographs)
    chinese_chars = re.findall(r'[\u4e00-\u9fff]', text)
    return chinese_chars

def process_song_ci_to_tags(ci_file, pronunciation_file):
    """Main function to process Song Ci and convert characters to tag names"""
    
    print("Loading pronunciation database...")
    char_to_tag = load_pronunciation_db(pronunciation_file)
    print(f"Loaded {len(char_to_tag)} character mappings")
    
    print("\nParsing Song Ci poems from JSON...")
    poems = parse_ci_json(ci_file)
    print(f"Found {len(poems)} poems")
    
    results = []
    char_stats = defaultdict(int)
    
    for poem in poems:
        print(f"\n=== Poem {poem['poem_number']} ===")
        print(f"First part: {poem['first_part'][:50]}..." if len(poem['first_part']) > 50 else f"First part: {poem['first_part']}")
        print(f"Second part: {poem['second_part'][:50]}..." if len(poem['second_part']) > 50 else f"Second part: {poem['second_part']}")
        
        # Extract Chinese characters from full content
        chars = extract_chinese_chars(poem['full_content'])
        print(f"Chinese characters found: {len(chars)}")
        
        # Map characters to tags
        poem_result = {
            'poem_number': poem['poem_number'],
            'first_part': poem['first_part'],
            'second_part': poem['second_part'],
            'full_content': poem['full_content'],
            'characters': chars,
            'char_tag_mapping': []
        }
        
        for char in chars:
            char_stats[char] += 1
            tag = char_to_tag.get(char, 'UNKNOWN')
            poem_result['char_tag_mapping'].append({
                'character': char,
                'tag_name': tag
            })
        
        results.append(poem_result)
    
    # Print summary
    print(f"\n=== SUMMARY ===")
    print(f"Total poems processed: {len(poems)}")
    print(f"Total unique characters: {len(char_stats)}")
    
    # Characters with known tags
    known_chars = [char for char in char_stats.keys() if char in char_to_tag]
    unknown_chars = [char for char in char_stats.keys() if char not in char_to_tag]
    
    print(f"Characters with known tags: {len(known_chars)}")
    print(f"Characters with unknown tags: {len(unknown_chars)}")
    
    if unknown_chars:
        print(f"Unknown characters: {''.join(unknown_chars[:20])}{'...' if len(unknown_chars) > 20 else ''}")
    
    # Show most frequent characters
    print(f"\nMost frequent characters:")
    sorted_chars = sorted(char_stats.items(), key=lambda x: x[1], reverse=True)
    for char, count in sorted_chars[:10]:
        tag = char_to_tag.get(char, 'UNKNOWN')
        print(f"  {char} (appears {count} times) -> {tag}")
    
    return results, char_stats

def save_results_to_file(results, output_file):
    """Save the processing results to a text file"""
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("Song Ci Character to Tag Name Mapping Results (JSON Version)\n")
        f.write("=" * 60 + "\n\n")
        
        for result in results:
            f.write(f"Poem {result['poem_number']}:\n")
            f.write(f"First part: {result['first_part']}\n")
            f.write(f"Second part: {result['second_part']}\n")
            f.write(f"Character mappings:\n")
            
            for mapping in result['char_tag_mapping']:
                f.write(f"  {mapping['character']} -> {mapping['tag_name']}\n")
            f.write("\n" + "-" * 40 + "\n\n")

def save_results_to_json(results, char_stats, output_file):
    """Save the processing results to a JSON file"""
    output_data = {
        'summary': {
            'total_poems': len(results),
            'total_unique_characters': len(char_stats),
            'character_frequency': dict(char_stats)
        },
        'poems': results
    }
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output_data, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    # File paths
    ci_file = "ci.json"
    pronunciation_file = "香港中文大學粵語審音字庫 字表.xlsx"
    output_txt_file = "song_ci_json_tag_results.txt"
    output_json_file = "song_ci_json_tag_results.json"
    
    print("Song Ci Character to Tag Name Processor (JSON Version)")
    print("=" * 55)
    
    # Process the files
    results, char_stats = process_song_ci_to_tags(ci_file, pronunciation_file)
    
    # Save results
    print(f"\nSaving results to {output_txt_file} and {output_json_file}...")
    save_results_to_file(results, output_txt_file)
    save_results_to_json(results, char_stats, output_json_file)
    
    print(f"\nProcessing complete! Results saved to:")
    print(f"  - {output_txt_file} (human-readable)")
    print(f"  - {output_json_file} (machine-readable)")
    
    # Display first poem's character mappings as example
    if results:
        print(f"\nExample - First 10 character mappings from Poem 1:")
        for i, mapping in enumerate(results[0]['char_tag_mapping'][:10]):
            print(f"  {mapping['character']} -> {mapping['tag_name']}")
        if len(results[0]['char_tag_mapping']) > 10:
            print(f"  ... and {len(results[0]['char_tag_mapping']) - 10} more")
