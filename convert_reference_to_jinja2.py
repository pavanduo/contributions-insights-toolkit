#!/usr/bin/env python3
"""Convert reference HTML from monolithic commits to Jinja2 templates."""

import re
import subprocess

def convert_f_string_to_jinja2(html_content):
    """Convert Python f-string interpolations to Jinja2 syntax."""
    
    # First, unescape double braces from Python f-string
    html_content = html_content.replace('{{', '{').replace('}}', '}')
    
    # Pattern 1: Simple variables {username}, {pr_count}
    html_content = re.sub(r'{([a-zA-Z_][a-zA-Z0-9_]*)}', r'{{ \1 }}', html_content)
    
    # Pattern 2: Dictionary access {dict['key']}, {dict["key"]}
    html_content = re.sub(r'{([a-zA-Z_][a-zA-Z0-9_]*\[[^\}]+\])}', r'{{ \1 }}', html_content)
    
    # Pattern 3: Attribute access {obj.attr}
    html_content = re.sub(r'{([a-zA-Z_][a-zA-Z0-9_]*\.[a-zA-Z_][a-zA-Z0-9_]*)}', r'{{ \1 }}', html_content)
    
    return html_content

def extract_and_convert_pr_breakdown():
    """Extract and convert PR breakdown HTML."""
    
    result = subprocess.run(
        ['git', 'show', '2c1015d:src/generators/pr_breakdown_generator.py'],
        capture_output=True,
        text=True,
        cwd='/Users/pavan/Workspace/Cursor/contributions-insights-toolkit'
    )
    
    content = result.stdout
    lines = content.split('\n')
    start_idx = None
    end_idx = None
    
    for i, line in enumerate(lines):
        if 'html = f"""<!DOCTYPE' in line:
            start_idx = i
        if start_idx is not None and line.strip() == '"""' and i > start_idx + 10:
            end_idx = i
            break
    
    if start_idx is None or end_idx is None:
        print("Could not find HTML section")
        return None
    
    html_lines = lines[start_idx:end_idx + 1]
    html_lines[0] = html_lines[0].replace('        html = f"""', '')
    html_lines[-1] = html_lines[-1].replace('"""', '')
    
    html = '\n'.join(html_lines)
    html = convert_f_string_to_jinja2(html)
    
    return html

def extract_and_convert_code_review():
    """Extract and convert code review analysis HTML."""
    
    result = subprocess.run(
        ['git', 'show', '67a5155:src/generators/code_review_analysis_generator.py'],
        capture_output=True,
        text=True,
        cwd='/Users/pavan/Workspace/Cursor/contributions-insights-toolkit'
    )
    
    content = result.stdout
    lines = content.split('\n')
    start_idx = None
    end_idx = None
    
    for i, line in enumerate(lines):
        if 'html = f"""<!DOCTYPE' in line:
            start_idx = i
        if start_idx is not None and line.strip() == '"""' and i > start_idx + 10:
            end_idx = i
            break
    
    if start_idx is None or end_idx is None:
        print("Could not find HTML section")
        return None
    
    html_lines = lines[start_idx:end_idx + 1]
    html_lines[0] = html_lines[0].replace('        html = f"""', '')
    html_lines[-1] = html_lines[-1].replace('"""', '')
    
    html = '\n'.join(html_lines)
    html = convert_f_string_to_jinja2(html)
    
    return html

if __name__ == '__main__':
    print("Extracting PR Breakdown HTML from commit 2c1015d...")
    pr_html = extract_and_convert_pr_breakdown()
    
    if pr_html:
        with open('/tmp/pr_breakdown_converted.html', 'w') as f:
            f.write(pr_html)
        print(f"PR Breakdown: {len(pr_html)} characters -> /tmp/pr_breakdown_converted.html")
    
    print("\nExtracting Code Review Analysis HTML from commit 67a5155...")
    code_review_html = extract_and_convert_code_review()
    
    if code_review_html:
        with open('/tmp/code_review_converted.html', 'w') as f:
            f.write(code_review_html)
        print(f"Code Review Analysis: {len(code_review_html)} characters -> /tmp/code_review_converted.html")
    
    print("\nConversion complete!")
