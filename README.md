# Password Wordlist Generator

A Python web application for generating targeted password wordlists from names, keywords, and personal information. This tool is designed for legitimate security testing and penetration testing purposes.

## Features

- **Smart Password Generation**: Creates password variations using common patterns and transformations
- **Multiple Input Types**: Accepts names, usernames, keywords, interests, locations, and other personal information
- **Complexity Control**: Adjustable complexity level to control wordlist size and variation depth
- **Advanced Transformations**: 
  - Capitalization variations (lowercase, uppercase, capitalize)
  - Leet speak substitutions (a→@, e→3, i→1, o→0, s→$, t→7, l→1)
  - Common number and year suffixes (123, 2024, 01, etc.)
  - Symbol additions (!@#$%&*?._-)
  - Word combinations and permutations
- **Export Options**: Download results as TXT wordlist, CSV report, or JSON data
- **Statistics & Analysis**: View wordlist statistics including length distribution and character patterns
- **Modern UI**: Clean, responsive interface with real-time preview

## Requirements

- Python 3.7+
- Flask

## Installation

1. Clone or download the project files
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the application:
   ```bash
   python app.py
   ```
4. Open your browser and navigate to `http://localhost:5000`

## Usage

1. **Enter Names & Personal Info**: Add names, usernames, company names, pet names, etc.
   - Example: `john smith johndoe acme corp fluffy`

2. **Add Keywords & Interests**: Include hobbies, interests, locations, favorite things
   - Example: `football manchester 2024 security admin`

3. **Set Complexity Level**: Use the slider to control generation complexity:
   - Simple (0.0): Basic variations, shorter wordlist
   - Complex (1.0): More transformations, longer combinations, larger wordlist

4. **Generate**: Click "Generate Wordlist" to create your password list

5. **Review Results**: View statistics and preview the first 100 passwords

6. **Download**: Export the complete wordlist in your preferred format

## Password Generation Logic

The tool applies multiple transformation techniques:

### Base Transformations
- **Capitalization**: lowercase, UPPERCASE, Capitalize, First Letter Only
- **Leet Speak**: Common character substitutions (a→@, e→3, etc.)

### Pattern Additions
- **Numbers**: Common years (2023, 2024), sequences (123, 1234)
- **Symbols**: Frequently used symbols (!@#$%&*?._-)
- **Combinations**: Word pairs, permutations, separator variations

### Complexity Scaling
- **Low Complexity**: 1,000-2,000 passwords, basic patterns
- **Medium Complexity**: 2,000-3,500 passwords, more variations
- **High Complexity**: 3,500-5,000 passwords, extensive combinations

## File Structure

```
M_Project/
├── app.py              # Main Flask application with password generation logic
├── requirements.txt    # Python dependencies
├── README.md          # This file
├── activity.log       # Activity log (created automatically)
├── templates/
│   └── index.html     # Password generator web interface
└── static/
    └── style.css      # CSS styling
```

## Configuration

You can modify the following parameters in `app.py`:

- `COMMON_YEARS`: List of years to append to passwords
- `COMMON_NUMBERS`: Number sequences to use
- `COMMON_SYMBOLS`: Symbols for password variations
- `COMMON_SUFFIXES`: Common endings to append
- Complexity scaling factors and limits

## Ethical Use & Legal Notice

**⚠️ IMPORTANT: This tool is for legitimate security testing purposes only.**

- Only use on systems you own or have explicit written permission to test
- Comply with all applicable laws and regulations
- Respect terms of service and acceptable use policies
- Use responsibly for authorized penetration testing, security audits, or educational purposes

**Unauthorized use of this tool for malicious purposes is illegal and unethical.**

## Activity Logging

All wordlist generation requests are logged with:
- Timestamp
- User IP address
- Number of input names and words
- Generated wordlist size

## License

This project is provided as-is for educational and legitimate security testing purposes. Users are solely responsible for ensuring their use complies with all applicable laws and regulations.
