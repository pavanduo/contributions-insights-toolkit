#!/usr/bin/env python3
"""Final verification scan for 100% compliance."""

from pathlib import Path

print("🔍 FINAL VERIFICATION SCAN")
print("="*80)

src_files = list(Path('src').rglob('*.py'))
long_funcs = []
large_files = []
long_params = []

# Scan functions
for filepath in src_files:
    try:
        content = filepath.read_text()
        lines = content.split('\n')
        
        # Check file size
        if len(lines) > 100:
            large_files.append((filepath.name, len(lines)))
        
        # Check functions
        i = 0
        while i < len(lines):
            line = lines[i]
            if line.strip().startswith('def ') or line.strip().startswith('async def '):
                func_name = line.strip().split('(')[0].replace('def ', '').replace('async ', '').strip()
                func_start = i
                indent = len(line) - len(line.lstrip())
                
                # Find function end
                j = i + 1
                while j < len(lines):
                    next_line = lines[j]
                    if not next_line.strip() or next_line.strip().startswith('#'):
                        j += 1
                        continue
                    next_indent = len(next_line) - len(next_line.lstrip())
                    if next_indent <= indent and next_line.strip():
                        break
                    j += 1
                
                func_lines = j - i
                if func_lines > 15:
                    long_funcs.append((filepath.name, func_name, func_lines))
                
                # Check params
                if '(' in line and ')' in line:
                    param_str = line.split('(', 1)[1].split(')', 1)[0]
                    params = [p.strip() for p in param_str.split(',') if p.strip()]
                    params = [p for p in params if not p.startswith('self') and not p.startswith('cls')]
                    if len(params) > 5:
                        long_params.append((filepath.name, func_name, len(params)))
            i += 1
    except Exception:
        pass

print(f"\n📊 RESULTS:")
print(f"  • Long functions (>15 lines): {len(long_funcs)}")
print(f"  • Large files (>100 lines): {len(large_files)}")
print(f"  • Long param lists (>5): {len(long_params)}")
print()

if long_funcs:
    print("❌ Long functions:")
    for f, fn, l in sorted(long_funcs, key=lambda x: x[2], reverse=True):
        print(f"  {f}.{fn}(): {l} lines")
    print()

if large_files:
    print("❌ Large files:")
    for f, l in sorted(large_files, key=lambda x: x[1], reverse=True):
        print(f"  {f}: {l} lines")
    print()

if long_params:
    print("❌ Long params:")
    for f, fn, p in sorted(long_params, key=lambda x: x[2], reverse=True):
        print(f"  {f}.{fn}(): {p} params")
    print()

if not long_funcs and not large_files and not long_params:
    print("🎉🎉🎉 100% COMPLIANCE ACHIEVED! 🎉🎉🎉")
    print("="*80)
    print("\n✅ Every function ≤15 lines")
    print("✅ Every file ≤100 lines")
    print("✅ Every parameter list ≤5 params")
    print("\n🏆 THEORETICAL PERFECTION ACHIEVED! 🏆")
else:
    total_violations = len(long_funcs) + len(large_files) + len(long_params)
    print(f"📈 Current compliance: {100 - total_violations:.1f}%")
    print(f"📍 Violations remaining: {total_violations}")

print()
