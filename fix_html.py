import re

def fix_ui_py():
    with open('ui.py', 'r', encoding='utf-8') as f:
        content = f.read()

    # Add textwrap import if missing
    if 'import textwrap' not in content:
        content = content.replace('import json', 'import json\nimport textwrap')

    # Replace st.markdown(f"""...""", unsafe_allow_html=True) with dedent
    # We will just manually fix the welcome card and dashboard
    
    # Fix welcome card
    start_welcome = content.find('def _render_welcome_card() -> None:')
    end_welcome = content.find('def render_dashboard_page() -> None:')
    
    if start_welcome != -1 and end_welcome != -1:
        welcome_code = content[start_welcome:end_welcome]
        # Remove all leading spaces from the HTML blocks to prevent markdown code block rendering
        new_welcome_code = welcome_code.replace('        <div class="ai-card', '<div class="ai-card')
        new_welcome_code = new_welcome_code.replace('            <div style="flex: 0 0 100px;', '<div style="flex: 0 0 100px;')
        new_welcome_code = new_welcome_code.replace('            </div>\n            <div style="flex: 1;', '</div>\n<div style="flex: 1;')
        new_welcome_code = new_welcome_code.replace('                <div style="position: absolute;', '<div style="position: absolute;')
        new_welcome_code = new_welcome_code.replace('                <h3', '<h3')
        new_welcome_code = new_welcome_code.replace('                <p', '<p')
        new_welcome_code = new_welcome_code.replace('                <ul', '<ul')
        new_welcome_code = new_welcome_code.replace('                    <li', '<li')
        new_welcome_code = new_welcome_code.replace('                </ul>', '</ul>')
        new_welcome_code = new_welcome_code.replace('        </div>', '</div>')
        new_welcome_code = new_welcome_code.replace('    <svg', '<svg')
        new_welcome_code = new_welcome_code.replace('        <rect', '<rect')
        new_welcome_code = new_welcome_code.replace('        <circle', '<circle')
        new_welcome_code = new_welcome_code.replace('        <path', '<path')
        new_welcome_code = new_welcome_code.replace('        <line', '<line')
        new_welcome_code = new_welcome_code.replace('    </svg>', '</svg>')

        content = content[:start_welcome] + new_welcome_code + content[end_welcome:]

    # Fix dashboard page
    start_dash = content.find('def render_dashboard_page() -> None:')
    end_dash = content.find('def render_profile_page() -> None:')
    
    if start_dash != -1 and end_dash != -1:
        dash_code = content[start_dash:end_dash]
        new_dash_code = dash_code.replace('        <div class="ai-card', '<div class="ai-card')
        new_dash_code = new_dash_code.replace('            <h2', '<h2')
        new_dash_code = new_dash_code.replace('            <p', '<p')
        new_dash_code = new_dash_code.replace('            <div', '<div')
        new_dash_code = new_dash_code.replace('                <span', '<span')
        new_dash_code = new_dash_code.replace('                <p', '<p')
        new_dash_code = new_dash_code.replace('                <div', '<div')
        new_dash_code = new_dash_code.replace('        </div>', '</div>')
        
        new_dash_code = new_dash_code.replace('        <div class="ai-card-secondary', '<div class="ai-card-secondary')
        new_dash_code = new_dash_code.replace('            <table', '<table')
        new_dash_code = new_dash_code.replace('                <tr', '<tr')
        new_dash_code = new_dash_code.replace('                <td', '<td')
        
        # fix checklist item
        new_dash_code = new_dash_code.replace('                <div class="fade-in"', '<div class="fade-in"')
        new_dash_code = new_dash_code.replace('                            background:', 'background:')
        new_dash_code = new_dash_code.replace('                    <span', '<span')

        content = content[:start_dash] + new_dash_code + content[end_dash:]

    with open('ui.py', 'w', encoding='utf-8') as f:
        f.write(content)
    print("Fixed indentation.")

if __name__ == "__main__":
    fix_ui_py()
