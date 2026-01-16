"""PR Breakdown CSS - Split into modules"""

# Base styles
BASE_STYLES = """
* { 
    margin: 0; padding: 0; box-sizing: border-box; 
}
body { 
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; 
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
    min-height: 100vh; 
    padding: 20px; 
}
.container { 
    max-width: 1400px; 
    margin: 0 auto; 
    background: white; 
    border-radius: 20px; 
    box-shadow: 0 20px 60px rgba(0,0,0,0.3); 
    overflow: hidden; 
}
.header { 
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
    color: white; 
    padding: 40px; 
    text-align: center; 
    position: relative; 
}
.header h1 { 
    font-size: 2.5em; 
    margin-bottom: 20px; 
}
.content { 
    padding: 40px; 
}
"""

# Stats card styles
STATS_STYLES = """
.stats-grid { 
    display: grid; 
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); 
    gap: 20px; 
    margin-bottom: 40px; 
}
.stat-card { 
    background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%); 
    padding: 25px; 
    border-radius: 15px; 
    text-align: center; 
}
.stat-card.primary { 
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
    color: white; 
}
.stat-card.success { 
    background: linear-gradient(135deg, #84fab0 0%, #8fd3f4 100%); 
}
.stat-value { 
    font-size: 2.5em; 
    font-weight: 700; 
    margin-bottom: 10px; 
}
.stat-label { 
    font-size: 0.9em; 
    opacity: 0.9; 
}
"""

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
