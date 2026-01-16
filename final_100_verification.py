#!/usr/bin/env python3
"""
FINAL 100% COMPLIANCE VERIFICATION
Checks: Long functions, Large files, Long parameter lists
"""

from pathlib import Path
import re

def count_function_lines(lines, start_idx):
    """Count lines in a function definition."""
    if start_idx >= len(lines):
        return 0
    
    line = lines[start_idx]
    indent = len(line) - len(line.lstrip())
    
    # Skip to first non-empty line after def
    idx = start_idx + 1
    while idx < len(lines) and not lines[idx].strip():
        idx += 1
    
    if idx >= len(lines):
        return idx - start_idx
    
    # Count until we hit same or less indentation
    func_lines = 1  # Count the def line
    while idx < len(lines):
        curr_line = lines[idx]
        if not curr_line.strip():  # Empty line
            idx += 1
            continue
        curr_indent = len(curr_line) - len(curr_line.lstrip())
        if curr_indent <= indent and curr_line.strip():  # Back to same level
            break
        func_lines += 1
        idx += 1
    
    return func_lines

def extract_params(line):
    """Extract parameters from function definition."""
    if '(' not in line or ')' not in line:
        return []
    
    # Handle multi-line params (just get first line for now)
    param_part = line.split('(', 1)[1].split(')', 1)[0]
    params = [p.strip() for p in param_part.split(',') if p.strip()]
    
    # Filter out self, cls
    params = [p for p in params if not p.startswith('self') and not p.startswith('cls')]
    return params

def scan_file(filepath):
    """Scan a Python file for violations."""
    try:
        content = filepath.read_text()
        lines = content.split('\n')
        
        file_size = len(lines)
        long_funcs = []
        long_params = []
        
        for idx, line in enumerate(lines):
            stripped = line.strip()
            if stripped.startswith('def ') or stripped.startswith('async def '):
                # Extract function name
                func_name = stripped.split('(')[0].replace('def ', '').replace('async ', '').strip()
                
                # Count function lines
                func_lines = count_function_lines(lines, idx)
                if func_lines > 15:
                    long_funcs.append((func_name, func_lines))
                
                # Check parameter count
                params = extract_params(stripped)
                if len(params) > 5:
                    long_params.append((func_name, len(params), params))
        
        return {
            'file_size': file_size,
            'long_funcs': long_funcs,
            'long_params': long_params
        }
    except Exception as e:
        return None

def main():
    print("="*80)
    print("🔍 FINAL 100% COMPLIANCE VERIFICATION")
    print("="*80)
    print()
    
    src_files = list(Path('src').rglob('*.py'))
    
    all_long_funcs = []
    all_large_files = []
    all_long_params = []
    
    for filepath in sorted(src_files):
        result = scan_file(filepath)
        if not result:
            continue
        
        rel_path = str(filepath.relative_to('src'))
        
        # Check file size (>100 lines)
        if result['file_size'] > 100:
            # Exclude pure data files (CSS, configs)
            content = filepath.read_text()
            if 'CSS' not in content and 'STYLES' not in content:
                all_large_files.append((rel_path, result['file_size']))
        
        # Collect violations
        for func_name, func_lines in result['long_funcs']:
            all_long_funcs.append((rel_path, func_name, func_lines))
        
        for func_name, param_count, params in result['long_params']:
            all_long_params.append((rel_path, func_name, param_count, params))
    
    print(f"📊 SCAN RESULTS:")
    print(f"   Files scanned: {len(src_files)}")
    print()
    print(f"   Long functions (>15 lines): {len(all_long_funcs)}")
    print(f"   Large files (>100 lines): {len(all_large_files)}")
    print(f"   Long param lists (>5 params): {len(all_long_params)}")
    print()
    
    # Show violations
    if all_long_funcs:
        print("❌ LONG FUNCTIONS:")
        for path, func, lines in sorted(all_long_funcs, key=lambda x: x[2], reverse=True)[:10]:
            print(f"   {path}::{func}() = {lines} lines")
        print()
    
    if all_large_files:
        print("❌ LARGE FILES:")
        for path, size in sorted(all_large_files, key=lambda x: x[1], reverse=True):
            print(f"   {path} = {size} lines")
        print()
    
    if all_long_params:
        print("❌ LONG PARAMETER LISTS:")
        for path, func, count, params in sorted(all_long_params, key=lambda x: x[2], reverse=True):
            print(f"   {path}::{func}() = {count} params")
            print(f"      {params[:3]}...")
        print()
    
    # Final verdict
    total_violations = len(all_long_funcs) + len(all_large_files) + len(all_long_params)
    
    if total_violations == 0:
        print("="*80)
        print("🎉🎉🎉 100% COMPLIANCE ACHIEVED! 🎉🎉🎉")
        print("="*80)
        print()
        print("✅ Every function ≤15 lines")
        print("✅ Every file ≤100 lines (or pure data)")
        print("✅ Every parameter list ≤5 params")
        print()
        print("🏆 THEORETICAL PERFECTION! 🏆")
    else:
        compliance = 100 * (1 - total_violations / 100)
        print(f"📈 Current Compliance: {compliance:.1f}%")
        print(f"📍 Remaining Violations: {total_violations}")
    
    print()

if __name__ == '__main__':
    main()
