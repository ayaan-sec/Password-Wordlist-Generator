from flask import Flask, render_template, request, jsonify, send_file
import re
from collections import Counter
import json
import csv
import io
import datetime
import os
import itertools
import logging

app = Flask(__name__)

# Setup logging
logging.basicConfig(
    filename='activity.log',
    level=logging.INFO,
    format='%(asctime)s - %(message)s'
)

# Common password patterns and transformations
COMMON_YEARS = ['2023', '2024', '2025', '1990', '1991', '1992', '1993', '1994', '1995', '1996', '1997', '1998', '1999', '2000', '2001', '2002', '2003', '2004', '2005']
COMMON_NUMBERS = ['1', '12', '123', '1234', '12345', '123456', '0', '01', '02', '03', '99', '2023', '2024']
COMMON_SYMBOLS = ['!', '@', '#', '$', '%', '&', '*', '?', '.', '_', '-']
COMMON_SUFFIXES = ['123', '12', '1', '!', '@', '#', '$', '2023', '2024', '01', '02', '03']

class PasswordGenerator:
    def __init__(self):
        self.generated_passwords = set()
    
    def clean_input(self, text):
        """Clean and normalize input text"""
        # Remove extra whitespace and split into words
        words = re.sub(r'[^\w\s]', ' ', text).split()
        return [word.strip() for word in words if word.strip()]
    
    def apply_common_transformations(self, word):
        """Apply common password transformations to a word"""
        transformations = [word]
        
        # Capitalization variations
        transformations.extend([
            word.lower(),
            word.upper(),
            word.capitalize(),
            word.lower().capitalize(),
        ])
        
        # Leet speak transformations
        leet_map = {
            'a': '@', 'A': '@',
            'e': '3', 'E': '3',
            'i': '1', 'I': '1',
            'o': '0', 'O': '0',
            's': '$', 'S': '$',
            't': '7', 'T': '7',
            'l': '1', 'L': '1'
        }
        
        leet_word = word
        for char, replacement in leet_map.items():
            leet_word = leet_word.replace(char, replacement)
        if leet_word != word:
            transformations.append(leet_word)
        
        return list(set(transformations))
    
    def generate_combinations(self, words, max_combinations=2):
        """Generate combinations of words"""
        combinations = []
        
        # Single words with transformations
        for word in words:
            combinations.extend(self.apply_common_transformations(word))
        
        # Two-word combinations
        if max_combinations >= 2 and len(words) > 1:
            for combo in itertools.combinations(words, 2):
                for perm in itertools.permutations(combo):
                    combined = ''.join(perm)
                    combinations.extend(self.apply_common_transformations(combined))
                    
                    # Also try with common separators
                    for sep in ['', '_', '-', '.']:
                        separated = sep.join(perm)
                        combinations.extend(self.apply_common_transformations(separated))
        
        return list(set(combinations))
    
    def add_common_patterns(self, base_words):
        """Add common password patterns"""
        patterns = []
        
        for word in base_words:
            # Add numbers and years
            for suffix in COMMON_SUFFIXES:
                patterns.extend([
                    word + suffix,
                    suffix + word,
                    word.capitalize() + suffix,
                ])
            
            # Add symbols
            for symbol in COMMON_SYMBOLS[:5]:  # Limit to most common
                patterns.extend([
                    word + symbol,
                    symbol + word,
                    word + symbol + '1',
                    word + '1' + symbol,
                ])
        
        return patterns
    
    def generate_wordlist(self, names, words, complexity_level=0.5):
        """Generate password wordlist from names and words"""
        all_inputs = []
        
        # Clean inputs
        if names:
            all_inputs.extend(self.clean_input(names))
        if words:
            all_inputs.extend(self.clean_input(words))
        
        if not all_inputs:
            return []
        
        # Generate base combinations
        max_combos = 3 if complexity_level > 0.7 else 2
        base_passwords = self.generate_combinations(all_inputs, max_combos)
        
        # Add common patterns
        pattern_passwords = self.add_common_patterns(base_passwords[:50])  # Limit base words
        
        # Combine all passwords
        all_passwords = list(set(base_passwords + pattern_passwords))
        
        # Filter by length and complexity
        min_length = 4 if complexity_level < 0.3 else 6
        max_length = 20 if complexity_level < 0.7 else 30
        
        filtered_passwords = [
            pwd for pwd in all_passwords 
            if min_length <= len(pwd) <= max_length
        ]
        
        # Sort by length and frequency patterns
        filtered_passwords.sort(key=lambda x: (len(x), x.lower()))
        
        # Limit total count based on complexity
        max_count = int(1000 + (complexity_level * 4000))  # 1000-5000 passwords
        
        return filtered_passwords[:max_count]

class WordlistAnalyzer:
    def __init__(self):
        pass
    
    def analyze_passwords(self, passwords):
        """Analyze generated password list"""
        if not passwords:
            return {}
        
        # Length distribution
        length_dist = Counter(len(pwd) for pwd in passwords)
        
        # Character type analysis
        has_numbers = sum(1 for pwd in passwords if any(c.isdigit() for c in pwd))
        has_symbols = sum(1 for pwd in passwords if any(c in COMMON_SYMBOLS for c in pwd))
        has_mixed_case = sum(1 for pwd in passwords if any(c.isupper() for c in pwd) and any(c.islower() for c in pwd))
        
        # Common patterns
        ends_with_numbers = sum(1 for pwd in passwords if pwd and pwd[-1].isdigit())
        starts_with_capital = sum(1 for pwd in passwords if pwd and pwd[0].isupper())
        
        return {
            'total_passwords': len(passwords),
            'length_distribution': dict(length_dist.most_common()),
            'has_numbers_percent': round((has_numbers / len(passwords)) * 100, 1),
            'has_symbols_percent': round((has_symbols / len(passwords)) * 100, 1),
            'has_mixed_case_percent': round((has_mixed_case / len(passwords)) * 100, 1),
            'ends_with_numbers_percent': round((ends_with_numbers / len(passwords)) * 100, 1),
            'starts_with_capital_percent': round((starts_with_capital / len(passwords)) * 100, 1),
            'avg_length': round(sum(len(pwd) for pwd in passwords) / len(passwords), 1)
        }

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/generate', methods=['POST'])
def generate_wordlist():
    try:
        data = request.get_json()
        names = data.get('names', '').strip()
        words = data.get('words', '').strip()
        complexity_level = float(data.get('complexity_level', 0.5))
        user_ip = request.remote_addr
        
        # Validate inputs
        if not names and not words:
            return jsonify({'error': 'At least names or words are required'}), 400
        
        # Log the activity
        logging.info(f"IP: {user_ip} | Names: {len(names.split()) if names else 0} | Words: {len(words.split()) if words else 0}")
        
        # Generate password wordlist
        generator = PasswordGenerator()
        passwords = generator.generate_wordlist(names, words, complexity_level)
        
        if not passwords:
            return jsonify({'error': 'No passwords could be generated from the provided input'}), 400
        
        # Analyze the generated wordlist
        analyzer = WordlistAnalyzer()
        analysis = analyzer.analyze_passwords(passwords)
        
        # Store results in session for download (simplified - in production use proper session management)
        global last_generated_passwords
        last_generated_passwords = passwords
        
        results = {
            'passwords': passwords[:100],  # Return first 100 for preview
            'analysis': analysis,
            'total_generated': len(passwords)
        }
        
        return jsonify(results)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Global variable to store last generated passwords (simplified for demo)
last_generated_passwords = []

@app.route('/download/<format_type>')
def download_results(format_type):
    try:
        global last_generated_passwords
        
        if not last_generated_passwords:
            return jsonify({'error': 'No wordlist available for download. Generate a wordlist first.'}), 400
        
        if format_type == 'txt':
            # Create wordlist file
            output = io.StringIO()
            output.write(f"# Password Wordlist\n")
            output.write(f"# Generated on: {datetime.datetime.now().isoformat()}\n")
            output.write(f"# Total passwords: {len(last_generated_passwords)}\n")
            output.write("# \n")
            
            for password in last_generated_passwords:
                output.write(password + "\n")
            
            content = output.getvalue()
            output.close()
            
            return send_file(
                io.BytesIO(content.encode()),
                mimetype='text/plain',
                as_attachment=True,
                download_name='password_wordlist.txt'
            )
        
        elif format_type == 'csv':
            output = io.StringIO()
            writer = csv.writer(output)
            writer.writerow(['Password', 'Length', 'Has_Numbers', 'Has_Symbols', 'Mixed_Case'])
            
            for password in last_generated_passwords:
                has_numbers = any(c.isdigit() for c in password)
                has_symbols = any(c in COMMON_SYMBOLS for c in password)
                mixed_case = any(c.isupper() for c in password) and any(c.islower() for c in password)
                
                writer.writerow([password, len(password), has_numbers, has_symbols, mixed_case])
            
            content = output.getvalue()
            output.close()
            
            return send_file(
                io.BytesIO(content.encode()),
                mimetype='text/csv',
                as_attachment=True,
                download_name='password_wordlist.csv'
            )
        
        elif format_type == 'json':
            analyzer = WordlistAnalyzer()
            analysis = analyzer.analyze_passwords(last_generated_passwords)
            
            results = {
                'timestamp': datetime.datetime.now().isoformat(),
                'passwords': last_generated_passwords,
                'analysis': analysis
            }
            
            return send_file(
                io.BytesIO(json.dumps(results, indent=2).encode()),
                mimetype='application/json',
                as_attachment=True,
                download_name='password_wordlist.json'
            )
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
