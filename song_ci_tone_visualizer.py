#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Song Ci Tone Sequence Visualizer
Generates JSON data and HTML UI for visualizing and comparing tone sequences
"""

import json
import re
from collections import defaultdict

# Tone category mappings
TONE_CATEGORIES = {
    'Udef_YamPing': {
        'name_zh': '陰平',
        'name_en': 'Yam Ping',
        'symbol': '平',
        'color': '#FF6B6B',
        'short': '陰'
    },
    'Udef_YeungPing': {
        'name_zh': '陽平',
        'name_en': 'Yeung Ping', 
        'symbol': '平',
        'color': '#4ECDC4',
        'short': '陽'
    },
    'Udef_Sheung Shing': {
        'name_zh': '上聲',
        'name_en': 'Sheung Shing',
        'symbol': '上',
        'color': '#45B7D1',
        'short': '上'
    },
    'Udef_HoeiShing': {
        'name_zh': '去聲',
        'name_en': 'Hoei Shing',
        'symbol': '去',
        'color': '#96CEB4',
        'short': '去'
    },
    'Udef_YapShing': {
        'name_zh': '入聲',
        'name_en': 'Yap Shing',
        'symbol': '入',
        'color': '#FFEAA7',
        'short': '入'
    },
    'UNKNOWN': {
        'name_zh': '未知',
        'name_en': 'Unknown',
        'symbol': '?',
        'color': '#DDD',
        'short': '?'
    }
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
            
            # Get poem text from the corrected JSON structure
            if '玉蝴蝶' in poem_obj:
                full_text = poem_obj['玉蝴蝶']
                # Remove HTML tags
                clean_text = re.sub(r'<[^>]+>', '', full_text)
                poem_info['text'] = clean_text
                
                # Extract Chinese characters
                chars = extract_chinese_chars(clean_text)
                poem_info['characters'] = chars
            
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

def generate_tone_sequence_data(poems, pronunciation_data):
    """Generate detailed tone sequence data for each poem"""
    char_mappings = pronunciation_data['character_mappings']
    
    poems_data = []
    
    for poem in poems:
        # Create character-by-character tone sequence
        char_sequence = []
        
        for i, char in enumerate(poem['characters']):
            tag = char_mappings.get(char, 'UNKNOWN')
            tone_info = TONE_CATEGORIES.get(tag, TONE_CATEGORIES['UNKNOWN'])
            
            char_data = {
                'position': i + 1,
                'character': char,
                'tone_tag': tag,
                'tone_name_zh': tone_info['name_zh'],
                'tone_name_en': tone_info['name_en'],
                'tone_symbol': tone_info['symbol'],
                'tone_color': tone_info['color'],
                'tone_short': tone_info['short']
            }
            char_sequence.append(char_data)
        
        # Calculate tone statistics
        tone_stats = defaultdict(int)
        for char_data in char_sequence:
            tone_stats[char_data['tone_tag']] += 1
        
        # Create poem data
        poem_data = {
            'poem_number': poem['poem_number'],
            'title': poem['title'],
            'total_characters': len(poem['characters']),
            'character_sequence': char_sequence,
            'tone_statistics': dict(tone_stats),
            'tone_pattern': [char_data['tone_short'] for char_data in char_sequence]
        }
        
        poems_data.append(poem_data)
    
    return poems_data

def save_tone_data_json(poems_data, output_file):
    """Save tone sequence data to JSON file"""
    output_data = {
        'metadata': {
            'title': 'Liu Yong Song Ci Tone Analysis',
            'total_poems': len(poems_data),
            'tone_categories': TONE_CATEGORIES
        },
        'poems': poems_data
    }
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output_data, f, ensure_ascii=False, indent=2)
    
    print(f"Tone sequence data saved to {output_file}")

def generate_html_ui(poems_data, output_file):
    """Generate HTML UI for tone sequence visualization and comparison"""
    
    html_content = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>宋詞聲調分析 - 柳永《玉蝴蝶》</title>
    <style>
        body {{
            font-family: 'Microsoft YaHei', 'SimSun', serif;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        
        h1 {{
            text-align: center;
            color: #333;
            margin-bottom: 30px;
            font-size: 2.5em;
        }}
        
        .controls {{
            margin-bottom: 30px;
            text-align: center;
        }}
        
        .poem-selector {{
            margin: 10px;
            padding: 10px 20px;
            font-size: 16px;
            border: 2px solid #ddd;
            border-radius: 5px;
            cursor: pointer;
            background: white;
            transition: all 0.3s;
        }}
        
        .poem-selector.active {{
            background: #4ECDC4;
            color: white;
            border-color: #4ECDC4;
        }}
        
        .poem-selector:hover {{
            border-color: #4ECDC4;
        }}
        
        .legend {{
            display: flex;
            justify-content: center;
            flex-wrap: wrap;
            margin-bottom: 30px;
            padding: 20px;
            background: #f9f9f9;
            border-radius: 8px;
        }}
        
        .legend-item {{
            display: flex;
            align-items: center;
            margin: 5px 15px;
            font-size: 14px;
        }}
        
        .legend-color {{
            width: 20px;
            height: 20px;
            border-radius: 3px;
            margin-right: 8px;
        }}
        
        .poem-container {{
            margin-bottom: 40px;
            padding: 20px;
            border: 2px solid #eee;
            border-radius: 8px;
            background: white;
        }}
        
        .poem-title {{
            font-size: 1.5em;
            font-weight: bold;
            margin-bottom: 15px;
            color: #333;
            text-align: center;
        }}
        
        .poem-stats {{
            text-align: center;
            margin-bottom: 20px;
            color: #666;
            font-size: 14px;
        }}
        
        .character-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(40px, 1fr));
            gap: 2px;
            max-width: 800px;
            margin: 0 auto;
        }}
        
        .character-cell {{
            position: relative;
            width: 40px;
            height: 60px;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            border: 1px solid #ddd;
            border-radius: 4px;
            cursor: pointer;
            transition: all 0.2s;
        }}
        
        .character-cell:hover {{
            transform: scale(1.1);
            z-index: 10;
            box-shadow: 0 4px 8px rgba(0,0,0,0.2);
        }}
        
        .character {{
            font-size: 18px;
            font-weight: bold;
            color: #333;
        }}
        
        .tone-mark {{
            font-size: 10px;
            color: white;
            background: rgba(0,0,0,0.7);
            padding: 1px 4px;
            border-radius: 2px;
            margin-top: 2px;
        }}
        
        .comparison-mode {{
            display: none;
        }}
        
        .comparison-mode.active {{
            display: block;
        }}
        
        .comparison-grid {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
            margin-top: 20px;
        }}
        
        .tone-pattern {{
            margin-top: 15px;
            padding: 10px;
            background: #f0f0f0;
            border-radius: 5px;
            font-family: monospace;
            font-size: 12px;
            word-break: break-all;
        }}
        
        .statistics {{
            margin-top: 20px;
            padding: 15px;
            background: #f9f9f9;
            border-radius: 5px;
        }}
        
        .stat-item {{
            display: inline-block;
            margin: 5px 10px;
            padding: 5px 10px;
            border-radius: 15px;
            font-size: 12px;
            color: white;
        }}
        
        .hidden {{
            display: none;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>宋詞聲調分析 - 柳永《玉蝴蝶》</h1>
        
        <div class="controls">
            <button class="poem-selector active" onclick="showSinglePoem(0)">第一首</button>
            <button class="poem-selector" onclick="showSinglePoem(1)">第二首</button>
            <button class="poem-selector" onclick="showSinglePoem(2)">第三首</button>
            <button class="poem-selector" onclick="showSinglePoem(3)">第四首</button>
            <button class="poem-selector" onclick="showSinglePoem(4)">第五首</button>
            <button class="poem-selector" onclick="showSinglePoem(5)">第六首</button>
            <button class="poem-selector" onclick="showComparison()">對比模式</button>
        </div>
        
        <div class="legend">
            <div class="legend-item">
                <div class="legend-color" style="background-color: {TONE_CATEGORIES['Udef_YamPing']['color']};"></div>
                <span>陰平 (Yam Ping)</span>
            </div>
            <div class="legend-item">
                <div class="legend-color" style="background-color: {TONE_CATEGORIES['Udef_YeungPing']['color']};"></div>
                <span>陽平 (Yeung Ping)</span>
            </div>
            <div class="legend-item">
                <div class="legend-color" style="background-color: {TONE_CATEGORIES['Udef_Sheung Shing']['color']};"></div>
                <span>上聲 (Sheung Shing)</span>
            </div>
            <div class="legend-item">
                <div class="legend-color" style="background-color: {TONE_CATEGORIES['Udef_HoeiShing']['color']};"></div>
                <span>去聲 (Hoei Shing)</span>
            </div>
            <div class="legend-item">
                <div class="legend-color" style="background-color: {TONE_CATEGORIES['Udef_YapShing']['color']};"></div>
                <span>入聲 (Yap Shing)</span>
            </div>
        </div>
        
        <div id="single-poem-mode">
            <!-- Single poem display will be inserted here -->
        </div>
        
        <div id="comparison-mode" class="comparison-mode">
            <div class="comparison-grid">
                <div id="comparison-left"></div>
                <div id="comparison-right"></div>
            </div>
        </div>
    </div>

    <script>
        const poemsData = {json.dumps(poems_data, ensure_ascii=False, indent=8)};
        
        let currentMode = 'single';
        let currentPoem = 0;
        let comparisonPoems = [0, 1];
        
        function createPoemDisplay(poemData, containerId) {{
            const container = document.getElementById(containerId);
            
            let html = `
                <div class="poem-container">
                    <div class="poem-title">第${{poemData.poem_number}}首 - ${{poemData.title}}</div>
                    <div class="poem-stats">總字數: ${{poemData.total_characters}} 字</div>
                    <div class="character-grid">
            `;
            
            poemData.character_sequence.forEach(charData => {{
                html += `
                    <div class="character-cell" style="background-color: ${{charData.tone_color}};" 
                         title="${{charData.character}} - ${{charData.tone_name_zh}} (${{charData.tone_name_en}})">
                        <div class="character">${{charData.character}}</div>
                        <div class="tone-mark">${{charData.tone_short}}</div>
                    </div>
                `;
            }});
            
            html += `
                    </div>
                    <div class="tone-pattern">
                        <strong>聲調序列:</strong> ${{poemData.tone_pattern.join('')}}
                    </div>
                    <div class="statistics">
                        <strong>聲調統計:</strong>
            `;
            
            Object.entries(poemData.tone_statistics).forEach(([tag, count]) => {{
                const toneInfo = getToneInfo(tag);
                html += `<span class="stat-item" style="background-color: ${{toneInfo.color}};">${{toneInfo.name_zh}}: ${{count}}</span>`;
            }});
            
            html += `
                    </div>
                </div>
            `;
            
            container.innerHTML = html;
        }}
        
        function getToneInfo(tag) {{
            const toneCategories = {{
                'Udef_YamPing': {{ name_zh: '陰平', color: '{TONE_CATEGORIES['Udef_YamPing']['color']}' }},
                'Udef_YeungPing': {{ name_zh: '陽平', color: '{TONE_CATEGORIES['Udef_YeungPing']['color']}' }},
                'Udef_Sheung Shing': {{ name_zh: '上聲', color: '{TONE_CATEGORIES['Udef_Sheung Shing']['color']}' }},
                'Udef_HoeiShing': {{ name_zh: '去聲', color: '{TONE_CATEGORIES['Udef_HoeiShing']['color']}' }},
                'Udef_YapShing': {{ name_zh: '入聲', color: '{TONE_CATEGORIES['Udef_YapShing']['color']}' }},
                'UNKNOWN': {{ name_zh: '未知', color: '{TONE_CATEGORIES['UNKNOWN']['color']}' }}
            }};
            return toneCategories[tag] || toneCategories['UNKNOWN'];
        }}
        
        function showSinglePoem(poemIndex) {{
            currentMode = 'single';
            currentPoem = poemIndex;
            
            // Update button states
            document.querySelectorAll('.poem-selector').forEach((btn, index) => {{
                if (index === poemIndex) {{
                    btn.classList.add('active');
                }} else {{
                    btn.classList.remove('active');
                }}
            }});
            
            // Show single poem mode
            document.getElementById('single-poem-mode').style.display = 'block';
            document.getElementById('comparison-mode').style.display = 'none';
            
            // Display the poem
            createPoemDisplay(poemsData[poemIndex], 'single-poem-mode');
        }}
        
        function showComparison() {{
            currentMode = 'comparison';
            
            // Update button states
            document.querySelectorAll('.poem-selector').forEach(btn => {{
                btn.classList.remove('active');
            }});
            document.querySelector('.poem-selector:last-child').classList.add('active');
            
            // Show comparison mode
            document.getElementById('single-poem-mode').style.display = 'none';
            document.getElementById('comparison-mode').style.display = 'block';
            
            // Display comparison
            createPoemDisplay(poemsData[0], 'comparison-left');
            createPoemDisplay(poemsData[1], 'comparison-right');
        }}
        
        // Initialize with first poem
        showSinglePoem(0);
    </script>
</body>
</html>"""
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"HTML UI saved to {output_file}")

if __name__ == "__main__":
    # File paths
    song_ci_file = "ci.json"
    pronunciation_file = "cantonese_pronunciation_db_all_tones.json"
    json_output = "song_ci_tone_sequences.json"
    html_output = "song_ci_tone_visualizer.html"
    
    print("Song Ci Tone Sequence Visualizer")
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
    
    # Generate tone sequence data
    print("Generating tone sequence data...")
    poems_data = generate_tone_sequence_data(poems, pronunciation_data)
    
    # Save JSON data
    print("Saving tone sequence JSON...")
    save_tone_data_json(poems_data, json_output)
    
    # Generate HTML UI
    print("Generating HTML UI...")
    generate_html_ui(poems_data, html_output)
    
    print(f"\n✅ Tone visualization system complete!")
    print(f"📄 JSON data: {json_output}")
    print(f"🌐 HTML UI: {html_output}")
    print(f"\nOpen {html_output} in your browser to view the interactive tone visualization!")
