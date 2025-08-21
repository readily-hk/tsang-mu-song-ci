#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Song Ci Tone Category Analysis
Analyzes the tone distribution of characters in Liu Yong's Song Ci poems
based on Cantonese pronunciation categories (陰平, 陽平, 上聲, 去聲, 入聲)
"""

import json
import re
from collections import Counter, defaultdict
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties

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
            
            f.write("\n#### Unknown Characters\n\n")
            if poem['unknown_chars']:
                unknown_str = ''.join(poem['unknown_chars'])
                f.write(f"`{unknown_str}`\n\n")
            else:
                f.write("No unknown characters in this poem.\n\n")
            
            f.write("---\n\n")

def create_tone_distribution_chart(overall_stats, output_file):
    """Create a pie chart showing the tone distribution"""
    try:
        # Get tone distribution data
        labels = []
        sizes = []
        
        for tag, count in overall_stats['tone_distribution'].items():
            labels.append(TONE_CATEGORIES.get(tag, tag))
            sizes.append(count)
        
        # Add unknown category
        unknown_count = overall_stats['total_chars'] - overall_stats['matched_chars']
        if unknown_count > 0:
            labels.append('Unknown')
            sizes.append(unknown_count)
        
        # Create pie chart
        plt.figure(figsize=(10, 6))
        plt.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90)
        plt.axis('equal')  # Equal aspect ratio ensures that pie is drawn as a circle
        plt.title('Tone Distribution in Liu Yong\'s Song Ci Poems')
        
        # Save to file
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        print(f"Chart saved to {output_file}")
        
        # Close the figure to free up memory
        plt.close()
        
        return True
    except Exception as e:
        print(f"Error creating chart: {e}")
        return False

def generate_excel_report(overall_stats, poem_stats, output_file):
    """Generate an Excel report with detailed statistics"""
    try:
        # Create a pandas Excel writer
        writer = pd.ExcelWriter(output_file, engine='openpyxl')
        
        # Overall statistics sheet
        overall_df = pd.DataFrame({
            'Metric': ['Total Characters', 'Matched Characters', 'Match Rate', 'Unique Unknown Characters'],
            'Value': [
                overall_stats['total_chars'],
                overall_stats['matched_chars'],
                f"{overall_stats['match_rate']:.1%}",
                overall_stats['unique_unknown_chars']
            ]
        })
        overall_df.to_excel(writer, sheet_name='Overall Stats', index=False)
        
        # Tone distribution sheet
        tone_dist = []
        for tag, count in overall_stats['tone_distribution'].items():
            category_name = TONE_CATEGORIES.get(tag, tag)
            percentage = count / overall_stats['matched_chars'] if overall_stats['matched_chars'] > 0 else 0
            tone_dist.append({
                'Tone Category': category_name,
                'Count': count,
                'Percentage': f"{percentage:.1%}"
            })
        
        # Add unknown category
        unknown_count = overall_stats['total_chars'] - overall_stats['matched_chars']
        if unknown_count > 0:
            percentage = unknown_count / overall_stats['total_chars']
            tone_dist.append({
                'Tone Category': 'Unknown',
                'Count': unknown_count,
                'Percentage': f"{percentage:.1%}"
            })
        
        tone_df = pd.DataFrame(tone_dist)
        tone_df.to_excel(writer, sheet_name='Tone Distribution', index=False)
        
        # Per-poem statistics
        poem_data = []
        for poem in poem_stats:
            poem_data.append({
                'Poem Number': poem['poem_number'],
                'Total Characters': poem['total_chars'],
                'Matched Characters': poem['matched_chars'],
                'Match Rate': f"{poem['match_rate']:.1%}",
                'Unknown Characters': ''.join(poem['unknown_chars'][:20]) + ('...' if len(poem['unknown_chars']) > 20 else '')
            })
        
        poem_df = pd.DataFrame(poem_data)
        poem_df.to_excel(writer, sheet_name='Poem Stats', index=False)
        
        # Individual poem tone sheets
        for poem in poem_stats:
            sheet_name = f'Poem {poem["poem_number"]} Tones'
            
            # Prepare data for this poem's tone distribution
            poem_tone_data = []
            
            for sheet_name, count in poem['tone_categories'].items():
                percentage = count / poem['total_chars'] if poem['total_chars'] > 0 else 0
                poem_tone_data.append({
                    'Tone Category': sheet_name,
                    'Count': count,
                    'Percentage': f"{percentage:.1%}"
                })
            
            # Unknown count for this poem
            unknown_count = poem['total_chars'] - poem['matched_chars']
            if unknown_count > 0:
                percentage = unknown_count / poem['total_chars']
                poem_tone_data.append({
                    'Tone Category': 'Unknown',
                    'Count': unknown_count,
                    'Percentage': f"{percentage:.1%}"
                })
            
            poem_tone_df = pd.DataFrame(poem_tone_data)
            poem_tone_df.to_excel(writer, sheet_name=f'Poem {poem["poem_number"]}', index=False)
        
        # Save the Excel file
        writer.save()
        print(f"Excel report saved to {output_file}")
        return True
    except Exception as e:
        print(f"Error generating Excel report: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    # File paths
    song_ci_file = "ci.json"
    pronunciation_file = "cantonese_pronunciation_db_all_tones.json"
    report_file = "song_ci_tone_analysis_report.md"
    chart_file = "song_ci_tone_distribution.png"
    excel_report = "song_ci_tone_analysis.xlsx"
    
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
    
    # Print summary
    print("\n=== ANALYSIS SUMMARY ===")
    print(f"Total characters: {overall_stats['total_chars']}")
    print(f"Characters matched: {overall_stats['matched_chars']} ({overall_stats['match_rate']:.1%})")
    print(f"Unique unknown characters: {overall_stats['unique_unknown_chars']}")
    
    print("\nTone distribution:")
    for tag, count in overall_stats['tone_distribution'].items():
        category_name = TONE_CATEGORIES.get(tag, tag)
        percentage = count / overall_stats['matched_chars'] if overall_stats['matched_chars'] > 0 else 0
        print(f"  {category_name}: {count} ({percentage:.1%})")
    
    # Generate reports
    print("\nGenerating reports...")
    generate_tone_report(overall_stats, poem_stats, report_file)
    create_tone_distribution_chart(overall_stats, chart_file)
    generate_excel_report(overall_stats, poem_stats, excel_report)
    
    print("\nAnalysis complete!")
    print(f"Report saved to {report_file}")
    print(f"Chart saved to {chart_file}")
    print(f"Excel report saved to {excel_report}")
