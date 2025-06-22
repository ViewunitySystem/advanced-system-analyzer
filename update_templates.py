#!/usr/bin/env python3
"""
Update all templates to include navbar with language selector and footer with Home link
"""

import os
import re

def add_navbar_and_footer(content, title="Advanced System Analyzer"):
    """Add navbar with language selector and footer with Home link"""
    
    # Add navbar after <body> tag
    navbar = f'''    <!-- Navigation -->
    <nav class="navbar navbar-expand-lg navbar-dark">
        <div class="container">
            <div class="d-flex align-items-center">
                <!-- Language Selector -->
                <div class="dropdown me-3">
                    <button class="btn btn-outline-light dropdown-toggle" type="button" id="languageDropdown" data-bs-toggle="dropdown">
                        <i class="fas fa-globe"></i> English
                    </button>
                    <ul class="dropdown-menu" id="languageMenu">
                        <li><a class="dropdown-item" href="?lang=en">English</a></li>
                        <li><a class="dropdown-item" href="?lang=es">Español</a></li>
                        <li><a class="dropdown-item" href="?lang=fr">Français</a></li>
                        <li><a class="dropdown-item" href="?lang=de">Deutsch</a></li>
                        <li><a class="dropdown-item" href="?lang=it">Italiano</a></li>
                        <li><a class="dropdown-item" href="?lang=ja">日本語</a></li>
                        <li><a class="dropdown-item" href="?lang=nl">Nederlands</a></li>
                    </ul>
                </div>
                <a class="navbar-brand ms-2" href="#">
                    <i class="fas fa-server"></i> {title}
                </a>
            </div>
            <div class="navbar-nav ms-auto">
                <a class="nav-link" href="#dashboard">Dashboard</a>
                <a class="nav-link" href="#statistics">Statistics</a>
                <a class="nav-link" href="#downloads">Downloads</a>
                <a class="nav-link" href="/docs">Documentation</a>
            </div>
        </div>
    </nav>'''
    
    # Add navbar styles to head
    navbar_styles = '''
        .navbar {
            background: rgba(44, 62, 80, 0.95) !important;
            backdrop-filter: blur(10px);
        }'''
    
    # Add footer before </body>
    footer = '''    <!-- Footer -->
    <footer class="text-center mt-5 mb-3">
        <a href="https://www.tel1.jouwweb.nl" class="btn btn-link" style="font-size:1.2rem;">Home</a>
    </footer>'''
    
    # Add navbar styles to existing style block
    if '<style>' in content:
        content = re.sub(r'(<style>.*?)(</style>)', 
                        r'\1' + navbar_styles + r'\2', 
                        content, flags=re.DOTALL)
    
    # Add navbar after <body>
    if '<body>' in content:
        content = re.sub(r'(<body>.*?)(<div|<nav|<main)', 
                        r'\1\n' + navbar + r'\n\n    \2', 
                        content, flags=re.DOTALL)
    
    # Add footer before </body>
    if '</body>' in content:
        content = re.sub(r'(.*?)(</body>)', 
                        r'\1\n' + footer + r'\n\2', 
                        content, flags=re.DOTALL)
    
    return content

def update_template_file(filename, title="Advanced System Analyzer"):
    """Update a single template file"""
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Check if already updated
        if 'https://www.tel1.jouwweb.nl' in content:
            print(f"✅ {filename} already updated")
            return
        
        updated_content = add_navbar_and_footer(content, title)
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(updated_content)
        
        print(f"✅ Updated {filename}")
        
    except Exception as e:
        print(f"❌ Error updating {filename}: {e}")

def main():
    """Update all templates"""
    templates_dir = "templates"
    
    # Define templates and their titles
    templates = [
        ("dashboard.html", "Advanced System Analyzer"),
        ("documentation.html", "Documentation"),
        ("index.html", "System Analyzer"),
        ("result.html", "Analysis Results"),
        ("review.html", "System Review"),
        ("international_documentation.html", "Documentation")
    ]
    
    print("🔧 Updating all templates...")
    
    for filename, title in templates:
        filepath = os.path.join(templates_dir, filename)
        if os.path.exists(filepath):
            update_template_file(filepath, title)
        else:
            print(f"⚠️  {filepath} not found")
    
    print("🎉 All templates updated!")

if __name__ == "__main__":
    main() 