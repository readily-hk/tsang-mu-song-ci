#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Song Ci Character-by-Character Tone Analysis
Shows exactly which characters belong to each tone category for each poem
Allows for detailed comparison between poems
"""

import json
import re
from collections import defaultdict, Counter

# Tone category names in English and Chinese
TONE_CATEGORIES = {
    'Udef_YamPing': '陰平 (Yam Ping)',
    'Udef_YeungPing': '陽平 (Yeung Ping)',
    'Udef_Sheung Shing': '上聲 (Sheung Shing)',
    'Udef_HoeiShing': '去聲 (Hoei Shing)',
    'Udef_YapShing': '入聲 (Yap Shing)',
}

def extract_chinese_chars(text):
    """Extract Chinese characters from text, excluding punctuation"""
    chinese_chars = re.findall(r'[\u4e00-\u9fff]', text)
    return chinese_chars

def load_song_ci_json(file_path):
    """Load Song Ci poems from JSON file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        poems = []
        for i, poem_obj in enumerate(data):
            poem_info = {
                'poem_number': i + 1,
                'title': '玉蝴蝶',
                'text': '',
                'characters': []
            }
            
            # Get poem text (combine both parts)
            for key, value in poem_obj.items():
                if key == '玉蝴蝶':
                    continue
                
                # Combine both parts
                full_text = key + value
                # Remove HTML tags
                clean_text = re.sub(r'<[^>]+>', '', full_text)
                poem_info['text'] = clean_text
                
                # Extract Chinese characters
                chars = extract_chinese_chars(clean_text)
                poem_info['characters'] = chars
                break
            
            poems.append(poem_info)
        
        return poems
    except Exception as e:
        print(f"Error loading Song Ci JSON: {e}")
        return []

def load_pronunciation_data(file_path):
    """Load pronunciation data from the comprehensive JSON file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data
    except Exception as e:
        print(f"Error loading pronunciation JSON: {e}")
        return None

def analyze_character_tone_breakdown(poems, pronunciation_data):
    """Analyze character-by-character tone breakdown for each poem"""
    char_mappings = pronunciation_data['character_mappings']
    
    poem_breakdowns = []
    
    for poem in poems:
        # Group characters by tone category
        tone_groups = defaultdict(list)
        char_frequencies = Counter(poem['characters'])
        
        for char in poem['characters']:
            tag = char_mappings.get(char, 'UNKNOWN')
            tone_groups[tag].append(char)
        
        # Create unique character lists for each tone
        unique_tone_chars = {}
        for tag, chars in tone_groups.items():
            unique_chars = list(set(chars))
            unique_chars.sort()  # Sort for consistent ordering
            unique_tone_chars[tag] = unique_chars
        
        poem_breakdown = {
            'poem_number': poem['poem_number'],
            'total_chars': len(poem['characters']),
            'unique_chars': len(set(poem['characters'])),
            'tone_groups': dict(tone_groups),
            'unique_tone_chars': unique_tone_chars,
            'char_frequencies': dict(char_frequencies)
        }
        
        poem_breakdowns.append(poem_breakdown)
    
    return poem_breakdowns

def generate_character_breakdown_report(poem_breakdowns, output_file):
    """Generate detailed character-by-character breakdown report"""
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("# Song Ci Character-by-Character Tone Analysis\n\n")
        f.write("This report shows exactly which characters belong to each tone category for each poem.\n\n")
        
        # Summary table
        f.write("## Summary Table\n\n")
        f.write("| Poem | Total Chars | Unique Chars | 陰平 | 陽平 | 上聲 | 去聲 | 入聲 | Unknown |\n")
        f.write("|------|-------------|--------------|------|------|------|------|------|----------|\n")
        
        for breakdown in poem_breakdowns:
            poem_num = breakdown['poem_number']
            total = breakdown['total_chars']
            unique = breakdown['unique_chars']
            
            # Count unique characters in each tone category
            counts = {}
            for tag in ['Udef_YamPing', 'Udef_YeungPing', 'Udef_Sheung Shing', 'Udef_HoeiShing', 'Udef_YapShing', 'UNKNOWN']:
                unique_chars = breakdown['unique_tone_chars'].get(tag, [])
                counts[tag] = len(unique_chars)
            
            f.write(f"| {poem_num} | {total} | {unique} | {counts['Udef_YamPing']} | {counts['Udef_YeungPing']} | {counts['Udef_Sheung Shing']} | {counts['Udef_HoeiShing']} | {counts['Udef_YapShing']} | {counts['UNKNOWN']} |\n")
        
        # Detailed breakdown for each poem
        f.write("\n## Detailed Character Breakdown by Poem\n\n")
        
        for breakdown in poem_breakdowns:
            f.write(f"### Poem {breakdown['poem_number']}\n\n")
            f.write(f"**Total characters:** {breakdown['total_chars']} | **Unique characters:** {breakdown['unique_chars']}\n\n")
            
            # Show characters for each tone category
            for tag in ['Udef_YamPing', 'Udef_YeungPing', 'Udef_Sheung Shing', 'Udef_HoeiShing', 'Udef_YapShing', 'UNKNOWN']:
                category_name = TONE_CATEGORIES.get(tag, tag)
                unique_chars = breakdown['unique_tone_chars'].get(tag, [])
                
                if unique_chars:
                    f.write(f"**{category_name}** ({len(unique_chars)} unique characters):\n")
                    
                    # Show characters with their frequencies
                    char_freq_list = []
                    for char in unique_chars:
                        freq = breakdown['char_frequencies'][char]
                        if freq > 1:
                            char_freq_list.append(f"{char}({freq})")
                        else:
                            char_freq_list.append(char)
                    
                    # Group characters in lines of reasonable length
                    chars_per_line = 20
                    for i in range(0, len(char_freq_list), chars_per_line):
                        line_chars = char_freq_list[i:i+chars_per_line]
                        f.write(f"  {''.join(line_chars)}\n")
                    f.write("\n")
            
            f.write("---\n\n")
        
        # Cross-poem comparison
        f.write("## Cross-Poem Character Comparison\n\n")
        
        # Find characters that appear in all poems
        all_chars_by_poem = [set(breakdown['char_frequencies'].keys()) for breakdown in poem_breakdowns]
        common_chars = set.intersection(*all_chars_by_poem)
        
        if common_chars:
            f.write(f"### Characters appearing in ALL poems ({len(common_chars)} characters):\n")
            common_chars_sorted = sorted(list(common_chars))
            f.write(f"`{''.join(common_chars_sorted)}`\n\n")
        
        # Find unique characters for each poem
        f.write("### Characters unique to each poem:\n\n")
        for i, breakdown in enumerate(poem_breakdowns):
            poem_chars = set(breakdown['char_frequencies'].keys())
            other_poems_chars = set()
            for j, other_breakdown in enumerate(poem_breakdowns):
                if i != j:
                    other_poems_chars.update(other_breakdown['char_frequencies'].keys())
            
            unique_to_poem = poem_chars - other_poems_chars
            if unique_to_poem:
                unique_sorted = sorted(list(unique_to_poem))
                f.write(f"**Poem {breakdown['poem_number']}** ({len(unique_to_poem)} unique): `{''.join(unique_sorted)}`\n\n")
            else:
                f.write(f"**Poem {breakdown['poem_number']}**: No unique characters\n\n")

def print_character_breakdown_summary(poem_breakdowns):
    """Print character breakdown summary to console"""
    print("\n" + "=" * 80)
    print("CHARACTER-BY-CHARACTER TONE BREAKDOWN")
    print("=" * 80)
    
    for breakdown in poem_breakdowns:
        print(f"\n📝 POEM {breakdown['poem_number']} ({breakdown['total_chars']} total, {breakdown['unique_chars']} unique characters)")
        print("-" * 60)
        
        for tag in ['Udef_YamPing', 'Udef_YeungPing', 'Udef_Sheung Shing', 'Udef_HoeiShing', 'Udef_YapShing', 'UNKNOWN']:
            category_name = TONE_CATEGORIES.get(tag, tag)
            unique_chars = breakdown['unique_tone_chars'].get(tag, [])
            
            if unique_chars:
                print(f"\n{category_name} ({len(unique_chars)} unique):")
                
                # Show first 30 characters with frequencies
                char_display = []
                for char in unique_chars[:30]:
                    freq = breakdown['char_frequencies'][char]
                    if freq > 1:
                        char_display.append(f"{char}({freq})")
                    else:
                        char_display.append(char)
                
                print(f"  {''.join(char_display)}")
                if len(unique_chars) > 30:
                    print(f"  ... and {len(unique_chars) - 30} more characters")
    
    # Cross-poem comparison summary
    print(f"\n🔍 CROSS-POEM COMPARISON:")
    all_chars_by_poem = [set(breakdown['char_frequencies'].keys()) for breakdown in poem_breakdowns]
    common_chars = set.intersection(*all_chars_by_poem)
    
    print(f"Characters in ALL poems: {len(common_chars)}")
    if common_chars:
        common_sample = ''.join(sorted(list(common_chars))[:20])
        if len(common_chars) > 20:
            common_sample += f"... (+{len(common_chars)-20} more)"
        print(f"  Sample: {common_sample}")
    
    print(f"\nUnique characters per poem:")
    for i, breakdown in enumerate(poem_breakdowns):
        poem_chars = set(breakdown['char_frequencies'].keys())
        other_poems_chars = set()
        for j, other_breakdown in enumerate(poem_breakdowns):
            if i != j:
                other_poems_chars.update(other_breakdown['char_frequencies'].keys())
        
        unique_to_poem = poem_chars - other_poems_chars
        print(f"  Poem {breakdown['poem_number']}: {len(unique_to_poem)} unique characters")

if __name__ == "__main__":
    # File paths
    song_ci_file = "ci.json"
    pronunciation_file = "cantonese_pronunciation_db_all_tones.json"
    report_file = "song_ci_character_tone_breakdown.md"
    
    print("Song Ci Character-by-Character Tone Analysis")
    print("=" * 60)
    
    # Load Song Ci poems
    print("Loading Song Ci poems...")
    poems = load_song_ci_json(song_ci_file)
    print(f"Loaded {len(poems)} poems")
    
    # Load pronunciation data
    print("Loading pronunciation database...")
    pronunciation_data = load_pronunciation_data(pronunciation_file)
    if not pronunciation_data:
        print("Failed to load pronunciation data. Exiting.")
        exit(1)
    
    print(f"Loaded pronunciation database with {len(pronunciation_data['character_mappings'])} characters")
    
    # Analyze character breakdown
    print("Analyzing character-by-character tone breakdown...")
    poem_breakdowns = analyze_character_tone_breakdown(poems, pronunciation_data)
    
    # Print summary
    print_character_breakdown_summary(poem_breakdowns)
    
    # Generate detailed report
    print(f"\nGenerating detailed character breakdown report...")
    generate_character_breakdown_report(poem_breakdowns, report_file)
    
    print(f"\n✅ Character breakdown analysis complete!")
    print(f"📄 Detailed report saved to: {report_file}")
