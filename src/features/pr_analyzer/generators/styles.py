"""PR Analyzer CSS Styles for dashboard tables and cards."""
from .base_styles import BASE_STYLES, STATS_STYLES

# Table styles
TABLE_STYLES = """
.pr-table { 
    width: 100%; 
    border-collapse: collapse; 
    background: white; 
    border-radius: 10px; 
    overflow: hidden; 
}
.pr-table thead { 
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
    color: white; 
}
.pr-table th { 
    padding: 15px; 
    text-align: left; 
    font-weight: 600; 
}
.pr-table td { 
    padding: 15px; 
    border-bottom: 1px solid #e9ecef; 
}
.pr-table tr:hover { 
    background: #f8f9fa; 
    cursor: pointer; 
}
.pr-number { 
    color: #667eea; 
    font-weight: 600; 
    text-decoration: none; 
}
"""

# Modal styles  
MODAL_STYLES = """
.modal { 
    display: none; 
    position: fixed; 
    z-index: 1000; 
    left: 0; 
    top: 0; 
    width: 100%; 
    height: 100%; 
    background: rgba(0,0,0,0.7); 
}
.modal-content { 
    background: white; 
    margin: 5% auto; 
    padding: 0; 
    width: 90%; 
    max-width: 1200px; 
    border-radius: 20px; 
}
.modal-header { 
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
    color: white; 
    padding: 30px; 
}
.close { 
    color: white; 
    float: right; 
    font-size: 35px; 
    font-weight: bold; 
    cursor: pointer; 
}
"""

CSS_STYLES = f"<style>{BASE_STYLES}{STATS_STYLES}{TABLE_STYLES}{MODAL_STYLES}</style>"
