#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Song Ci Character to Tag Name Processor
Reads Song Ci poems and maps each character to its tag name using pronunciation database
"""

import pandas as pd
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

def parse_ci_md(md_file):
    """Parse the ci.md file to extract poem content"""
    poems = []
    try:
        with open(md_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Extract table rows
        lines = content.strip().split('\n')
        for line in lines:
            if line.startswith('|') and '玉蝴蝶' in line:
                # Split by | and get the poem content (second column)
                parts = line.split('|')
                if len(parts) >= 3:
                    poem_content = parts[2].strip()
                    # Remove HTML tags like <br><br>
                    poem_content = re.sub(r'<[^>]+>', '', poem_content)
                    poems.append(poem_content)
    except Exception as e:
        print(f"Error reading ci.md file: {e}")
    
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
    
    print("\nParsing Song Ci poems...")
    poems = parse_ci_md(ci_file)
    print(f"Found {len(poems)} poems")
    
    results = []
    char_stats = defaultdict(int)
    
    for i, poem in enumerate(poems, 1):
        print(f"\n=== Poem {i} ===")
        print(f"Content: {poem[:50]}..." if len(poem) > 50 else f"Content: {poem}")
        
        # Extract Chinese characters
        chars = extract_chinese_chars(poem)
        print(f"Chinese characters found: {len(chars)}")
        
        # Map characters to tags
        poem_result = {
            'poem_number': i,
            'content': poem,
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
    
    return results, char_stats

def save_results_to_file(results, output_file):
    """Save the processing results to a text file"""
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("Song Ci Character to Tag Name Mapping Results\n")
        f.write("=" * 50 + "\n\n")
        
        for result in results:
            f.write(f"Poem {result['poem_number']}:\n")
            f.write(f"Content: {result['content']}\n")
            f.write(f"Character mappings:\n")
            
            for mapping in result['char_tag_mapping']:
                f.write(f"  {mapping['character']} -> {mapping['tag_name']}\n")
            f.write("\n" + "-" * 30 + "\n\n")

if __name__ == "__main__":
    # File paths
    ci_file = "ci.md"
    pronunciation_file = "香港中文大學粵語審音字庫 字表.xlsx"
    output_file = "song_ci_tag_results.txt"
    
    print("Song Ci Character to Tag Name Processor")
    print("=" * 40)
    
    # Process the files
    results, char_stats = process_song_ci_to_tags(ci_file, pronunciation_file)
    
    # Save results
    print(f"\nSaving results to {output_file}...")
    save_results_to_file(results, output_file)
    
    print(f"\nProcessing complete! Results saved to {output_file}")
    
    # Display first poem's character mappings as example
    if results:
        print(f"\nExample - First 10 character mappings from Poem 1:")
        for i, mapping in enumerate(results[0]['char_tag_mapping'][:10]):
            print(f"  {mapping['character']} -> {mapping['tag_name']}")
        if len(results[0]['char_tag_mapping']) > 10:
            print(f"  ... and {len(results[0]['char_tag_mapping']) - 10} more")
