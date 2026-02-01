#!/usr/bin/env python3
"""
TITAN-CORE Analysis Simulator
Simulates the PowerShell analysis engine functionality in Python
"""

import os
import json
import hashlib
import re
import sys
from datetime import datetime
from pathlib import Path
import argparse


def get_file_hash(filepath):
    """Generate MD5 hash for file"""
    with open(filepath, 'rb') as f:
        return hashlib.md5(f.read()).hexdigest()


def detect_language(extension):
    """Map file extension to language"""
    lang_map = {
        '.js': 'JavaScript', '.jsx': 'React', '.ts': 'TypeScript', '.tsx': 'React TS',
        '.py': 'Python', '.php': 'PHP', '.cs': 'C#', '.java': 'Java',
        '.html': 'HTML5', '.css': 'CSS3', '.scss': 'Sass', '.json': 'JSON',
        '.md': 'Markdown', '.ps1': 'PowerShell', '.sh': 'Shell Script'
    }
    return lang_map.get(extension.lower(), 'Other')


def get_file_category(extension):
    """Categorize file by extension"""
    categories = {
        'Frontend': ['.html', '.css', '.scss', '.js', '.jsx', '.ts', '.tsx'],
        'Backend': ['.py', '.php', '.cs', '.java', '.go', '.rb'],
        'Data': ['.json', '.xml', '.yaml', '.yml', '.sql', '.csv'],
        'DevOps': ['.sh', '.ps1', '.yml', '.yaml', '.dockerfile'],
        'Docs': ['.md', '.txt']
    }
    
    ext = extension.lower()
    for category, extensions in categories.items():
        if ext in extensions:
            return category
    return 'Other'


def analyze_security(content, lines_count, extension):
    """Analyze security risks in file"""
    threat_score = 0
    detected_threats = []
    attack_vector = "None"
    remediation = ""
    
    # High entropy strings (potential secrets)
    high_entropy_pattern = r"['\"`][A-Za-z0-9+/=]{30,}['\"`]"
    if re.search(high_entropy_pattern, content):
        threat_score += 25
        detected_threats.append("High Entropy String (Potential Key Leak)")
        attack_vector = "Data Exposure"
        remediation = "Found high entropy strings. Verify these aren't secrets."
    
    # Hardcoded credentials
    cred_pattern = r"(password|passwd|pwd|secret|api_key|token)\s*[:=]\s*['\"`][^\s]['\"`]"
    if re.search(cred_pattern, content, re.IGNORECASE):
        threat_score += 50
        detected_threats.append("OWASP: Credential Leakage")
        attack_vector = "Identity Theft"
        remediation = "Move values to environment variables or vault."
    
    # SQL injection patterns
    inject_pattern = r"(eval\(|exec\(|system\(|shell_exec|xp_cmdshell|\bSELECT\s+\*\s+FROM.*(\+|'|\"))"
    if re.search(inject_pattern, content, re.IGNORECASE):
        threat_score += 40
        detected_threats.append("OWASP: Injection Vulnerability")
        attack_vector = "RCE / SQLi"
        remediation = "Input sanitization is critical here."
    
    # Determine risk level
    if threat_score >= 50:
        verdict = "CRITICAL"
        level = 4
    elif threat_score >= 30:
        verdict = "High Risk"
        level = 3
    elif threat_score >= 15:
        verdict = "Warning"
        level = 2
    elif threat_score > 0:
        verdict = "Notice"
        level = 1
    else:
        verdict = "Stable"
        level = 0
    
    if not remediation and level > 0:
        remediation = "Review the highlighted lines manually."
    
    return {
        'Verdict': verdict,
        'RiskLevel': level,
        'RiskScore': threat_score,
        'Flags': " | ".join(detected_threats),
        'Vector': attack_vector,
        'Solution': remediation,
        'ForensicEvidence': ''
    }


def analyze_quality(content, extension, file_size):
    """Analyze code quality metrics"""
    lines = len(content.split('\n'))
    clean_content = re.sub(r'//.*|#.*|/\*[\s\S]*?\*/', '', content)  # Remove comments
    loc = len(clean_content.split('\n'))
    
    # Detect tech stack
    stack = []
    if re.search(r'useState|useEffect|jsx', content):
        stack.append("React Hook")
    if re.search(r'express|app\.get|app\.use', content):
        stack.append("Express.js")
    if re.search(r'def __init__|self\.', content):
        stack.append("Python OOP")
    
    # Code smells detection
    issues = []
    complexity_score = 0
    action_plan = ""
    code_snippet = ""
    
    # Cyclomatic complexity (decision points)
    decision_points = len(re.findall(r'(if\s*\(|else|case|default|for|while|catch|&&|\|\||\?|or\s+|and\s+)', clean_content))
    complexity_score += decision_points
    
    # Deep nesting detection
    if re.search(r'\n\s{16,}[^\s]', clean_content):
        issues.append("Deep Nesting Hell (>4 levels)")
        action_plan = "Code is deeply nested and hard to read. Use guard clauses or break into smaller functions."
        complexity_score += 20
        code_snippet = re.search(r'(?m)^(\s{12,}.{1,100})', content)
        if code_snippet:
            code_snippet = code_snippet.group(1).strip()
    
    # Magic numbers
    magic_nums = len(re.findall(r' [=<>] \d{2,}', clean_content))
    if magic_nums > 5:
        issues.append(f"Magic Numbers Detected ({magic_nums})")
        complexity_score += 5
        if not action_plan:
            action_plan = "Avoid using naked numbers in conditions. Replace with named constants."
            code_snippet = "Example: if status === 200 -> const HTTP_OK = 200;"
    
    # God functions
    if lines > 300 and extension.lower() in ['.js', '.ts', '.py', '.cs']:
        issues.append(f"God Class/File ({lines} Lines)")
        complexity_score += 30
        if not action_plan:
            action_plan = "File handles too many responsibilities. Break into separate services/utils."
    
    # Maintainability index calculation
    maintainability = 100 - (complexity_score * 0.5) - (lines / 50)
    maintainability = max(0, min(100, maintainability))
    
    # Technical debt estimation
    debt_minutes = 0
    if complexity_score > 10:
        debt_minutes = (complexity_score - 10) * 15
    debt_time = f"{debt_minutes:.1f} Mins"
    if debt_minutes > 60:
        debt_time = f"{debt_minutes/60:.1f} Hrs"
    
    # Tags
    tag_str = ", ".join(stack) if stack else "Standard"
    
    labels = ["✅ Clean"]
    if issues:
        labels = ["⚠️ Dirty"]
    if file_size > 100000:  # 100KB
        labels.append("📦 Heavy")
    if 'TODO' in content:
        labels.append("📌 WIP")
    
    return {
        'Score': int(maintainability),
        'ComplexityVal': complexity_score,
        'ComplexityLabel': "Critical" if complexity_score > 30 else ("High" if complexity_score > 10 else "Low"),
        'TechStack': tag_str,
        'DebtTime': debt_time,
        'Smells': " | ".join(issues),
        'Tags': " ".join(labels),
        'AutoFix_Title': issues[0] if issues else "None",
        'AutoFix_Guide': action_plan,
        'AutoFix_Snippet': code_snippet
    }


def categorize_quality(score):
    """Categorize quality score"""
    if 90 <= score <= 100:
        return "🟢 Clean"
    elif 70 <= score <= 89:
        return "🟡 Medium"
    else:
        return "🔴 Critical"


def categorize_complexity(complexity_val):
    """Categorize complexity"""
    if complexity_val > 40:
        return "Critical"
    elif complexity_val > 25:
        return "High"
    elif complexity_val > 10:
        return "Medium"
    else:
        return "Low"


def analyze_project(target_path):
    """Main analysis function"""
    print("TITAN CORE V9.0 ULTIMATE INITIALIZING...")
    print(f"Target: {target_path}")
    
    # Collect all files
    files = []
    exclude_dirs = {'node_modules', '.git', '.vs', 'dist', 'build', 'bin', 'obj', 'vendor', 'coverage', 'tmp', 'cache'}
    
    for root, dirs, filenames in os.walk(target_path):
        # Remove excluded directories from walk
        dirs[:] = [d for d in dirs if d not in exclude_dirs]
        
        for filename in filenames:
            if not filename.endswith(('.tmp', '.log', '.cache')):
                filepath = os.path.join(root, filename)
                if os.path.getsize(filepath) < 50 * 1024 * 1024:  # Less than 50MB
                    files.append(filepath)
    
    print(f"Found {len(files)} files to analyze")
    
    report = []
    stats = {
        'Files': 0, 'Lines': 0, 'HighRisks': 0, 'TechDebtCount': 0, 
        'LangMap': {}, 'Categories': {}
    }
    
    for i, filepath in enumerate(files):
        print(f"Analyzing {i+1}/{len(files)}: {os.path.basename(filepath)}")
        
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
        except Exception as e:
            print(f"Failed to read {filepath}: {e}")
            continue
        
        if not content.strip():
            continue
            
        stats['Files'] += 1
        lines_count = len(content.split('\n'))
        stats['Lines'] += lines_count
        
        ext = os.path.splitext(filepath)[1].lower()
        lang_name = detect_language(ext)
        category = get_file_category(ext)
        
        # Analyze risk and quality
        risk_data = analyze_security(content, lines_count, ext)
        quality_data = analyze_quality(content, ext, os.path.getsize(filepath))
        
        # Update statistics
        if risk_data['RiskLevel'] >= 3:  # High or Critical risk
            stats['HighRisks'] += 1
        if 'TODO' in content:
            stats['TechDebtCount'] += content.count('TODO')
        
        # Update language map
        if lang_name not in stats['LangMap']:
            stats['LangMap'][lang_name] = 0
        stats['LangMap'][lang_name] += 1
        
        # Update category map
        if category not in stats['Categories']:
            stats['Categories'][category] = 0
        stats['Categories'][category] += 1
        
        # Create report entry
        relative_path = os.path.relpath(filepath, target_path)
        dirname = os.path.dirname(relative_path)
        if dirname == '.':
            dirname = 'root'
            
        file_obj = {
            'ID': stats['Files'],
            'Name': os.path.basename(filepath),
            'Path': dirname,
            'Size': f"{os.path.getsize(filepath) / 1024:.2f} KB",
            'Type': lang_name,
            'Category': category,
            'Lines': lines_count,
            'Score': quality_data['Score'],
            'Complexity': quality_data['ComplexityLabel'],
            'Tags': quality_data['Tags'],
            'Functions': len(re.findall(r'function\s+\w+|def\s+\w+|public\s+\w+|private\s+\w+', content)),
            'Classes': len(re.findall(r'class\s+\w+|interface\s+\w+', content)),
            'Imports': len(re.findall(r'import|require|include|using', content)),
            'Risk': risk_data['Verdict'],
            'RiskVector': risk_data['Vector'],
            'OWASP': 'Compliant',
            'Reason': risk_data['Solution'],
            'Todos': len(re.findall(r'TODO|FIXME|HACK|XXX', content, re.IGNORECASE)),
            'FixTitle': quality_data['AutoFix_Title'],
            'FixSnippet': quality_data['AutoFix_Snippet'],
            'PerformanceScore': 100 if lines_count < 500 else (75 if lines_count < 1000 else 50),
            'LastMod': datetime.fromtimestamp(os.path.getmtime(filepath)).strftime('%Y-%m-%d'),
            'Created': datetime.fromtimestamp(os.path.getctime(filepath)).strftime('%Y-%m-%d'),
            'Extension': ext,
            'Hash': get_file_hash(filepath),
            'Preview': content[:1500].replace('<', '&lt;').replace('"', '&quot;').replace('\n', '\\n')[:500]
        }
        
        report.append(file_obj)
    
    # Calculate health score
    health_score = 100
    if stats['Files'] > 0:
        health_score -= (stats['HighRisks'] * 5)
        health_score -= (stats['TechDebtCount'] / 10)
        if stats['LangMap'].keys().__len__() > 3:  # Diversity bonus
            health_score += 5
    health_score = max(0, min(100, health_score))
    
    # Security score
    security_score = 100
    if stats['Files'] > 0:
        security_score -= (stats['HighRisks'] * 10)
        security_score = max(0, security_score)
    
    # Create final data
    final_data = {
        'Meta': {
            'Project': os.path.basename(target_path),
            'ScanDate': datetime.now().strftime('%Y-%m-%d %H:%M'),
            'Health': round(health_score),
            'SecurityScore': security_score,
            'Risks': stats['HighRisks'],
            'Debt': stats['TechDebtCount'],
            'LOC': stats['Lines'],
            'Files': stats['Files'],
            'CodeSmells': sum(1 for f in report if f['Score'] < 70),
            'Langs': stats['LangMap'],
            'Categories': stats['Categories'],
            'Version': 'V9.0 ULTIMATE',
            'DeepScan': False,
            'CloudSync': False
        },
        'Data': report
    }
    
    # Save to data.js
    with open('data.js', 'w', encoding='utf-8') as f:
        f.write(f"const titanData = {json.dumps(final_data, indent=2)};")
    
    # Save to scan_cache.json
    cache_data = {}
    for file_obj in report:
        filepath = os.path.join(target_path, file_obj['Path'], file_obj['Name'])
        cache_data[filepath] = {
            'Hash': file_obj['Hash'],
            'Data': file_obj
        }
    
    with open('scan_cache.json', 'w', encoding='utf-8') as f:
        f.write(json.dumps(cache_data, indent=2))
    
    # Generate reports
    generate_reports(final_data, target_path)
    
    # Print summary
    print("\nTITAN CORE V9.0 EXECUTION COMPLETED")
    print("=" * 50)
    print(f"Project Health: {round(health_score)}/100")
    print(f"Security Score: {security_score}/100")
    print(f"Files Analyzed: {stats['Files']}")
    print(f"Lines of Code: {stats['Lines']}")
    print(f"High Risk Files: {stats['HighRisks']}")
    print(f"Technical Debt: {stats['TechDebtCount']}")
    
    # Health recommendations
    print("\nHEALTH RECOMMENDATIONS:")
    if health_score < 50:
        print("- CRITICAL: Project needs immediate attention!")
    elif health_score < 70:
        print("- WARNING: Project needs significant improvements")
    elif health_score < 85:
        print("- GOOD: Project is healthy with minor issues")
    else:
        print("- EXCELLENT: Project is in great shape!")
    
    if stats['HighRisks'] > 0:
        print(f"- Address {stats['HighRisks']} high-risk security issues")
    if stats['TechDebtCount'] > 10:
        print(f"- Reduce technical debt: {stats['TechDebtCount']} items found")
    
    return final_data


def generate_reports(data, target_path):
    """Generate various report formats"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    project_name = os.path.basename(target_path)
    
    # JSON Report
    json_report = f"{project_name}_report_{timestamp}.json"
    with open(f'reports/{json_report}' if os.path.exists('reports') else json_report, 'w', encoding='utf-8') as f:
        f.write(json.dumps(data, indent=2))
    print(f"JSON Report: {json_report}")
    
    # CSV Summary
    csv_report = f"{project_name}_summary_{timestamp}.csv"
    summary = f"""Metric,Value
Project Name,{data['Meta']['Project']}
Health Score,{data['Meta']['Health']}
Security Score,{data['Meta']['SecurityScore']}
Files,{data['Meta']['Files']}
Lines,{data['Meta']['LOC']}
Risks,{data['Meta']['Risks']}
Technical Debt,{data['Meta']['Debt']}
Code Smells,{data['Meta']['CodeSmells']}
"""
    with open(f'reports/{csv_report}' if os.path.exists('reports') else csv_report, 'w', encoding='utf-8') as f:
        f.write(summary)
    print(f"CSV Summary: {csv_report}")
    
    # Markdown Report
    md_report = f"{project_name}_report_{timestamp}.md"
    md_content = f"""# TITAN Analysis Report

**Project:** {data['Meta']['Project']}  
**Scan Date:** {data['Meta']['ScanDate']}  
**Health Score:** {data['Meta']['Health']}/100  
**Security Score:** {data['Meta']['SecurityScore']}/100  

## Statistics
- **Files Analyzed:** {data['Meta']['Files']}
- **Lines of Code:** {data['Meta']['LOC']}
- **High-Risk Issues:** {data['Meta']['Risks']}
- **Technical Debt Items:** {data['Meta']['Debt']}

## Languages Used
"""
    for lang, count in data['Meta']['Langs'].items():
        md_content += f"- {lang}: {count} files\n"
    
    md_content += "\n## File Categories\n"
    for cat, count in data['Meta']['Categories'].items():
        md_content += f"- {cat}: {count} files\n"
    
    md_content += "\n## Summary\n"
    if data['Meta']['Health'] < 50:
        md_content += "- ⚠️ **CRITICAL:** Project requires immediate attention for security and quality issues.\n"
    elif data['Meta']['Health'] < 70:
        md_content += "- ⚠️ **WARNING:** Project has significant issues that need addressing.\n"
    elif data['Meta']['Health'] < 85:
        md_content += "- ✅ **GOOD:** Project is generally healthy with minor issues.\n"
    else:
        md_content += "- ✅ **EXCELLENT:** Project is in excellent condition.\n"
    
    with open(f'reports/{md_report}' if os.path.exists('reports') else md_report, 'w', encoding='utf-8') as f:
        f.write(md_content)
    print(f"Markdown Report: {md_report}")


def main():
    parser = argparse.ArgumentParser(description='TITAN Analysis Simulator')
    parser.add_argument('target', help='Target directory to analyze')
    parser.add_argument('--export-all', action='store_true', help='Export all report formats')
    
    args = parser.parse_args()
    
    # Create reports directory if needed
    os.makedirs('reports', exist_ok=True)
    
    # Run analysis
    result = analyze_project(args.target)
    
    print(f"\nAnalysis completed! Results saved to data.js and scan_cache.json")
    print(f"Reports generated in the reports/ directory")


if __name__ == "__main__":
    main()