"""PR Breakdown Base CSS Styles (≤100 lines)"""

# Base layout styles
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
