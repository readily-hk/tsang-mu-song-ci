#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Song Ci Tone Category Analysis (Simplified Version)
Analyzes the tone distribution of characters in Liu Yong's Song Ci poems
based on Cantonese pronunciation categories (陰平, 陽平, 上聲, 去聲, 入聲)
"""

import json
import re
from collections import Counter, defaultdict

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
                'title': '玉蝴蝶',  # Fixed title for all poems in this collection
                'text': '',
                'characters': []
            }
            
            # Get poem text (combine both parts)
            for key, value in poem_obj.items():
                if key == '玉蝴蝶':
                    continue  # Skip title key
                
                # Combine both parts
                full_text = key + value
                # Remove HTML tags
                clean_text = re.sub(r'<[^>]+>', '', full_text)
                poem_info['text'] = clean_text
                
                # Extract Chinese characters
                chars = extract_chinese_chars(clean_text)
                poem_info['characters'] = chars
                break  # Process only first key-value pair
            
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

def analyze_tone_distribution(poems, pronunciation_data):
    """Analyze the tone distribution of characters in the poems"""
    char_mappings = pronunciation_data['character_mappings']
    sheet_mappings = pronunciation_data.get('sheet_mappings', {})
    
    # Global statistics
    total_chars = 0
    matched_chars = 0
    tone_distribution = Counter()
    unknown_chars = set()
    
    # Per-poem statistics
    poem_stats = []
    
    for poem in poems:
        poem_total = len(poem['characters'])
        poem_matched = 0
        poem_tones = Counter()
        poem_unknown = set()
        
        for char in poem['characters']:
            total_chars += 1
            
            tag = char_mappings.get(char)
            if tag:
                matched_chars += 1
                tone_distribution[tag] += 1
                poem_matched += 1
                poem_tones[tag] += 1
            else:
                unknown_chars.add(char)
                poem_unknown.add(char)
        
        # Calculate which sheet/tone category the character belongs to
        tone_categories = {}
        for sheet_name, mappings in sheet_mappings.items():
            chars_in_sheet = set(mappings.keys())
            poem_chars_in_sheet = set(poem['characters']) & chars_in_sheet
            tone_categories[sheet_name] = len(poem_chars_in_sheet)
        
        # Store poem statistics
        poem_stats.append({
            'poem_number': poem['poem_number'],
            'total_chars': poem_total,
            'matched_chars': poem_matched,
            'match_rate': poem_matched / poem_total if poem_total > 0 else 0,
            'tone_distribution': dict(poem_tones),
            'tone_categories': tone_categories,
            'unknown_chars': list(poem_unknown)
        })
    
    # Overall statistics
    overall_stats = {
        'total_chars': total_chars,
        'matched_chars': matched_chars,
        'match_rate': matched_chars / total_chars if total_chars > 0 else 0,
        'tone_distribution': dict(tone_distribution),
        'unknown_chars': list(unknown_chars),
        'unique_unknown_chars': len(unknown_chars)
    }
    
    return overall_stats, poem_stats

def generate_tone_report(overall_stats, poem_stats, output_file):
    """Generate a detailed report on tone distribution"""
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("# Song Ci Tone Category Analysis Report\n\n")
        
        # Overall Statistics
        f.write("## Overall Statistics\n\n")
        f.write(f"- Total characters analyzed: {overall_stats['total_chars']}\n")
        f.write(f"- Characters matched in pronunciation database: {overall_stats['matched_chars']} ({overall_stats['match_rate']:.1%})\n")
        f.write(f"- Unique characters without tone information: {overall_stats['unique_unknown_chars']}\n\n")
        
        f.write("## Tone Distribution (Overall)\n\n")
        f.write("| Tone Category | Count | Percentage |\n")
        f.write("|--------------|-------|------------|\n")
        
        for tag, count in overall_stats['tone_distribution'].items():
            category_name = TONE_CATEGORIES.get(tag, tag)
            percentage = count / overall_stats['matched_chars'] if overall_stats['matched_chars'] > 0 else 0
            f.write(f"| {category_name} | {count} | {percentage:.1%} |\n")
        
        # Add unknown category
        unknown_count = overall_stats['total_chars'] - overall_stats['matched_chars']
        if unknown_count > 0:
            percentage = unknown_count / overall_stats['total_chars']
            f.write(f"| Unknown | {unknown_count} | {percentage:.1%} |\n")
        
        # Per-poem Statistics
        f.write("\n## Poem-by-Poem Analysis\n\n")
        
        for poem in poem_stats:
            f.write(f"### Poem {poem['poem_number']}\n\n")
            f.write(f"- Total characters: {poem['total_chars']}\n")
            f.write(f"- Characters matched: {poem['matched_chars']} ({poem['match_rate']:.1%})\n\n")
            
            f.write("#### Tone Categories\n\n")
            f.write("| Tone Category | Count | Percentage |\n")
            f.write("|--------------|-------|------------|\n")
            
            for sheet_name, count in poem['tone_categories'].items():
                percentage = count / poem['total_chars'] if poem['total_chars'] > 0 else 0
                f.write(f"| {sheet_name} | {count} | {percentage:.1%} |\n")
            
            # Add unknown for this poem
            unknown_count = poem['total_chars'] - poem['matched_chars']
            if unknown_count > 0:
                percentage = unknown_count / poem['total_chars']
                f.write(f"| Unknown | {unknown_count} | {percentage:.1%} |\n")
            
            f.write("\n#### Unknown Characters\n\n")
            if poem['unknown_chars']:
                unknown_str = ''.join(poem['unknown_chars'])
                f.write(f"`{unknown_str}`\n\n")
            else:
                f.write("No unknown characters in this poem.\n\n")
            
            f.write("---\n\n")

def print_analysis_summary(overall_stats, poem_stats):
    """Print a detailed analysis summary to console"""
    print("\n" + "=" * 60)
    print("SONG CI TONE CATEGORY ANALYSIS RESULTS")
    print("=" * 60)
    
    print(f"\n📊 OVERALL STATISTICS:")
    print(f"   Total characters: {overall_stats['total_chars']}")
    print(f"   Characters matched: {overall_stats['matched_chars']} ({overall_stats['match_rate']:.1%})")
    print(f"   Unique unknown characters: {overall_stats['unique_unknown_chars']}")
    
    print(f"\n🎵 TONE DISTRIBUTION (MATCHED CHARACTERS):")
    for tag, count in sorted(overall_stats['tone_distribution'].items(), key=lambda x: x[1], reverse=True):
        category_name = TONE_CATEGORIES.get(tag, tag)
        percentage = count / overall_stats['matched_chars'] if overall_stats['matched_chars'] > 0 else 0
        print(f"   {category_name}: {count} characters ({percentage:.1%})")
    
    # Unknown characters
    unknown_count = overall_stats['total_chars'] - overall_stats['matched_chars']
    if unknown_count > 0:
        percentage = unknown_count / overall_stats['total_chars']
        print(f"   Unknown: {unknown_count} characters ({percentage:.1%})")
    
    print(f"\n📝 POEM-BY-POEM BREAKDOWN:")
    for poem in poem_stats:
        print(f"\n   Poem {poem['poem_number']}:")
        print(f"     Total: {poem['total_chars']} chars, Matched: {poem['matched_chars']} ({poem['match_rate']:.1%})")
        
        # Show tone distribution for this poem
        tone_counts = []
        for sheet_name, count in poem['tone_categories'].items():
            if count > 0:
                tone_counts.append(f"{sheet_name}: {count}")
        
        if tone_counts:
            print(f"     Tones: {', '.join(tone_counts)}")
        
        if poem['unknown_chars']:
            unknown_preview = ''.join(poem['unknown_chars'][:10])
            if len(poem['unknown_chars']) > 10:
                unknown_preview += f"... (+{len(poem['unknown_chars'])-10} more)"
            print(f"     Unknown: {unknown_preview}")
    
    print(f"\n🔍 MOST FREQUENT UNKNOWN CHARACTERS:")
    unknown_char_freq = Counter()
    for poem in poem_stats:
        for char in poem['unknown_chars']:
            unknown_char_freq[char] += 1
    
    if unknown_char_freq:
        for char, freq in unknown_char_freq.most_common(20):
            print(f"   {char}: appears {freq} time(s)")
    else:
        print("   No unknown characters found!")

if __name__ == "__main__":
    # File paths
    song_ci_file = "ci.json"
    pronunciation_file = "cantonese_pronunciation_db_all_tones.json"
    report_file = "song_ci_tone_analysis_report.md"
    
    print("Song Ci Tone Category Analysis")
    print("=" * 50)
    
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
    
    # Analyze tone distribution
    print("Analyzing tone distribution...")
    overall_stats, poem_stats = analyze_tone_distribution(poems, pronunciation_data)
    
    # Print detailed analysis
    print_analysis_summary(overall_stats, poem_stats)
    
    # Generate markdown report
    print(f"\nGenerating detailed report...")
    generate_tone_report(overall_stats, poem_stats, report_file)
    
    print(f"\n✅ Analysis complete!")
    print(f"📄 Detailed report saved to: {report_file}")
