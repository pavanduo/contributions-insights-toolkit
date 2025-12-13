#!/usr/bin/env python3
"""
Generate interactive review interface with embedded comment data
"""

import json
import re
from html.parser import HTMLParser

class CommentExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.comments = []
        self.current_comment = {}
        self.in_comment_card = False
        self.in_pr_link = False
        self.in_author = False
        self.in_date = False
        self.in_body = False
        self.pr_link_count = 0
        self.body_content = []
        
    def handle_starttag(self, tag, attrs):
        attrs_dict = dict(attrs)
        
        if tag == 'div' and attrs_dict.get('class') == 'comment-card':
            self.in_comment_card = True
            self.current_comment = {}
            self.pr_link_count = 0
            self.body_content = []
            
        elif self.in_comment_card:
            if tag == 'a' and 'pr-link' in attrs_dict.get('class', ''):
                self.in_pr_link = True
                self.pr_link_count += 1
                if self.pr_link_count == 1:
                    self.current_comment['pr_url'] = attrs_dict.get('href', '')
                elif self.pr_link_count == 2:
                    self.current_comment['github_url'] = attrs_dict.get('href', '')
                    
            elif tag == 'span' and attrs_dict.get('class') == 'author-badge':
                self.in_author = True
                
            elif tag == 'span' and attrs_dict.get('class') == 'date':
                self.in_date = True
                
            elif tag == 'div' and attrs_dict.get('class') == 'comment-body':
                self.in_body = True
                
        if self.in_body:
            # Capture all HTML tags in body
            attrs_str = ' '.join([f'{k}="{v}"' for k, v in attrs])
            if attrs_str:
                self.body_content.append(f'<{tag} {attrs_str}>')
            else:
                self.body_content.append(f'<{tag}>')
    
    def handle_endtag(self, tag):
        if tag == 'div' and self.in_comment_card and not self.in_body:
            # Check if we have all required data
            if all(k in self.current_comment for k in ['pr_number', 'author', 'body_html', 'body_text']):
                self.comments.append(self.current_comment.copy())
            self.in_comment_card = False
            
        elif self.in_body and tag == 'div':
            self.current_comment['body_html'] = ''.join(self.body_content)
            self.in_body = False
        
        if self.in_body:
            self.body_content.append(f'</{tag}>')
            
        if tag == 'a':
            self.in_pr_link = False
        elif tag == 'span':
            if self.in_author:
                self.in_author = False
            elif self.in_date:
                self.in_date = False
    
    def handle_data(self, data):
        data = data.strip()
        if not data:
            return
            
        if self.in_pr_link and self.pr_link_count == 1:
            self.current_comment['pr_number'] = data
        elif self.in_author:
            self.current_comment['author'] = data
        elif self.in_date:
            self.current_comment['date'] = data
        elif self.in_body:
            self.body_content.append(data)
            if 'body_text' not in self.current_comment:
                self.current_comment['body_text'] = data
            else:
                self.current_comment['body_text'] += ' ' + data

print("Reading comments.html...")
with open('comments.html', 'r', encoding='utf-8') as f:
    html_content = f.read()

print("Extracting comment data...")
parser = CommentExtractor()
parser.feed(html_content)

comments = parser.comments
print(f"Extracted {len(comments)} comments")

# Generate the interactive HTML with embedded data
html_template = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Interactive Comment Review - Build Checklist Guide</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 1200px;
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
        }
        
        .header h1 {
            font-size: 2.5em;
            margin-bottom: 10px;
        }
        
        .progress-container {
            background: white;
            padding: 30px 40px;
            border-bottom: 2px solid #e9ecef;
        }
        
        .progress-bar {
            height: 30px;
            background: #e9ecef;
            border-radius: 15px;
            overflow: hidden;
            margin-bottom: 15px;
        }
        
        .progress-fill {
            height: 100%;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            transition: width 0.3s;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-weight: 600;
        }
        
        .progress-stats {
            display: flex;
            gap: 30px;
            justify-content: center;
            flex-wrap: wrap;
        }
        
        .stat {
            text-align: center;
        }
        
        .stat-number {
            font-size: 2em;
            font-weight: bold;
            color: #667eea;
        }
        
        .stat-label {
            color: #666;
            font-size: 0.9em;
        }
        
        .comment-review-area {
            padding: 40px;
        }
        
        .comment-card {
            background: #f8f9fa;
            padding: 30px;
            border-radius: 15px;
            margin-bottom: 30px;
            border: 3px solid #667eea;
        }
        
        .comment-meta {
            display: flex;
            gap: 15px;
            align-items: center;
            margin-bottom: 15px;
            flex-wrap: wrap;
        }
        
        .pr-link {
            font-weight: bold;
            color: #667eea;
            text-decoration: none;
            font-size: 1.1em;
        }
        
        .pr-link:hover {
            text-decoration: underline;
        }
        
        .author-badge {
            background: #667eea;
            color: white;
            padding: 5px 15px;
            border-radius: 20px;
            font-size: 0.9em;
            font-weight: 600;
        }
        
        .date {
            color: #999;
            font-size: 0.9em;
        }
        
        .comment-body {
            background: white;
            padding: 20px;
            border-radius: 10px;
            line-height: 1.6;
            margin-top: 15px;
            border-left: 4px solid #667eea;
            font-size: 1.05em;
        }
        
        .comment-body code {
            background: #f4f4f4;
            padding: 2px 6px;
            border-radius: 3px;
            font-family: 'Monaco', monospace;
        }
        
        .action-buttons {
            display: flex;
            gap: 20px;
            margin-top: 30px;
            align-items: center;
        }
        
        .btn {
            padding: 15px 40px;
            border: none;
            border-radius: 30px;
            font-size: 1.1em;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s;
        }
        
        .btn-skip {
            background: #dc3545;
            color: white;
        }
        
        .btn-skip:hover {
            background: #c82333;
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(220, 53, 69, 0.3);
        }
        
        .btn-keep {
            background: #28a745;
            color: white;
        }
        
        .btn-keep:hover {
            background: #218838;
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(40, 167, 69, 0.3);
        }
        
        .category-section {
            display: none;
            margin-top: 20px;
            padding: 20px;
            background: white;
            border-radius: 10px;
            border: 2px solid #28a745;
        }
        
        .category-section.active {
            display: block;
        }
        
        .category-label {
            font-weight: 600;
            color: #333;
            margin-bottom: 15px;
            font-size: 1.1em;
        }
        
        .category-options {
            display: flex;
            gap: 10px;
            flex-wrap: wrap;
            margin-bottom: 15px;
        }
        
        .category-btn {
            padding: 10px 20px;
            border: 2px solid #667eea;
            background: white;
            color: #667eea;
            border-radius: 20px;
            cursor: pointer;
            font-size: 0.95em;
            transition: all 0.2s;
        }
        
        .category-btn:hover {
            background: #667eea;
            color: white;
        }
        
        .category-btn.selected {
            background: #667eea;
            color: white;
        }
        
        .custom-category {
            display: flex;
            gap: 10px;
            margin-top: 10px;
        }
        
        .custom-category input {
            flex: 1;
            padding: 10px 15px;
            border: 2px solid #e9ecef;
            border-radius: 20px;
            font-size: 1em;
        }
        
        .custom-category input:focus {
            outline: none;
            border-color: #667eea;
        }
        
        .btn-submit-category {
            padding: 10px 30px;
            background: #667eea;
            color: white;
            border: none;
            border-radius: 20px;
            cursor: pointer;
            font-weight: 600;
        }
        
        .btn-submit-category:hover {
            background: #764ba2;
        }
        
        .completion-screen {
            display: none;
            text-align: center;
            padding: 60px 40px;
        }
        
        .completion-screen.active {
            display: block;
        }
        
        .completion-icon {
            font-size: 5em;
            margin-bottom: 20px;
        }
        
        .completion-screen h2 {
            font-size: 2.5em;
            color: #667eea;
            margin-bottom: 20px;
        }
        
        .btn-download {
            padding: 20px 50px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 30px;
            font-size: 1.2em;
            font-weight: 600;
            cursor: pointer;
            margin-top: 30px;
        }
        
        .btn-download:hover {
            transform: translateY(-3px);
            box-shadow: 0 10px 25px rgba(102, 126, 234, 0.4);
        }
        
        .navigation-buttons {
            display: flex;
            gap: 10px;
            justify-content: space-between;
            margin-top: 20px;
        }
        
        .btn-nav {
            padding: 10px 25px;
            background: #6c757d;
            color: white;
            border: none;
            border-radius: 20px;
            cursor: pointer;
            font-weight: 600;
        }
        
        .btn-nav:hover {
            background: #5a6268;
        }
        
        .btn-nav:disabled {
            opacity: 0.5;
            cursor: not-allowed;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📋 Build Your Review Checklist Guide</h1>
            <p>Review each comment and decide if it should be part of your checklist</p>
        </div>
        
        <div class="progress-container">
            <div class="progress-bar">
                <div class="progress-fill" id="progressFill">0%</div>
            </div>
            <div class="progress-stats">
                <div class="stat">
                    <div class="stat-number" id="reviewedCount">0</div>
                    <div class="stat-label">Reviewed</div>
                </div>
                <div class="stat">
                    <div class="stat-number" id="keptCount">0</div>
                    <div class="stat-label">Kept</div>
                </div>
                <div class="stat">
                    <div class="stat-number" id="skippedCount">0</div>
                    <div class="stat-label">Skipped</div>
                </div>
                <div class="stat">
                    <div class="stat-number" id="remainingCount">0</div>
                    <div class="stat-label">Remaining</div>
                </div>
            </div>
        </div>
        
        <div class="comment-review-area" id="reviewArea">
            <div class="comment-card" id="currentComment">
                <div class="comment-meta">
                    <a href="#" class="pr-link" id="prLink" target="_blank">Loading...</a>
                    <span style="color: #999;">|</span>
                    <a href="#" class="pr-link" id="githubLink" target="_blank" style="font-size: 0.9em;">View In Github</a>
                    <span class="author-badge" id="author">Loading...</span>
                    <span class="date" id="date">Loading...</span>
                </div>
                <div class="comment-body" id="commentBody">
                    Loading comments...
                </div>
                
                <div class="category-section" id="categorySection">
                    <div class="category-label">Select Category:</div>
                    <div class="category-options">
                        <button class="category-btn" data-category="Naming">Naming</button>
                        <button class="category-btn" data-category="Testing">Testing</button>
                        <button class="category-btn" data-category="Documentation">Documentation</button>
                        <button class="category-btn" data-category="Null Safety">Null Safety</button>
                        <button class="category-btn" data-category="Performance">Performance</button>
                        <button class="category-btn" data-category="Architecture">Architecture</button>
                        <button class="category-btn" data-category="Readability">Readability</button>
                        <button class="category-btn" data-category="Error Handling">Error Handling</button>
                        <button class="category-btn" data-category="Memory Management">Memory Management</button>
                        <button class="category-btn" data-category="Security">Security</button>
                        <button class="category-btn" data-category="Code Style">Code Style</button>
                        <button class="category-btn" data-category="Best Practices">Best Practices</button>
                    </div>
                    <div class="custom-category">
                        <input type="text" id="customCategory" placeholder="Or enter custom category...">
                        <button class="btn-submit-category" onclick="submitCategorization()">Confirm ✓</button>
                    </div>
                </div>
                
                <div class="action-buttons">
                    <button class="btn btn-skip" onclick="skipComment()">❌ Skip</button>
                    <button class="btn btn-keep" onclick="keepComment()">✅ Keep</button>
                </div>
                
                <div class="navigation-buttons">
                    <button class="btn-nav" onclick="previousComment()" id="btnPrev">← Previous</button>
                    <button class="btn-nav" onclick="nextComment()" id="btnNext">Skip for Now →</button>
                </div>
            </div>
        </div>
        
        <div class="completion-screen" id="completionScreen">
            <div class="completion-icon">🎉</div>
            <h2>Review Complete!</h2>
            <p style="font-size: 1.2em; color: #666; margin-bottom: 20px;">
                You've reviewed all <span id="totalReviewed">0</span> comments!<br>
                <strong id="finalKeptCount">0</strong> comments selected for your checklist guide.
            </p>
            <button class="btn-download" onclick="downloadChecklist()">📥 Download Checklist Guide</button>
            <button class="btn-download" onclick="restartReview()" style="background: #6c757d; margin-left: 20px;">🔄 Review Again</button>
        </div>
    </div>
    
    <script>
        // Embedded comment data
        const allComments = ''' + json.dumps(comments, indent=8) + ''';
        
        let currentIndex = 0;
        let reviewedComments = [];
        let selectedCategory = null;
        
        function init() {
            console.log(`Loaded ${allComments.length} comments`);
            loadProgress();
            updateProgress();
            showComment(currentIndex);
        }
        
        function showComment(index) {
            if (index < 0 || index >= allComments.length) return;
            
            const comment = allComments[index];
            document.getElementById('prLink').href = comment.pr_url || '#';
            document.getElementById('prLink').textContent = comment.pr_number || 'N/A';
            document.getElementById('githubLink').href = comment.github_url || comment.pr_url || '#';
            document.getElementById('author').textContent = comment.author || 'Unknown';
            document.getElementById('date').textContent = comment.date || 'N/A';
            document.getElementById('commentBody').innerHTML = comment.body_html || comment.body_text || 'No content';
            
            // Check if already reviewed
            const reviewed = reviewedComments[index];
            if (reviewed && reviewed.status === 'kept') {
                document.getElementById('categorySection').classList.add('active');
                if (reviewed.category) {
                    const buttons = document.querySelectorAll('.category-btn');
                    buttons.forEach(btn => {
                        if (btn.dataset.category === reviewed.category) {
                            btn.classList.add('selected');
                        } else {
                            btn.classList.remove('selected');
                        }
                    });
                    document.getElementById('customCategory').value = reviewed.category;
                }
            } else {
                document.getElementById('categorySection').classList.remove('active');
                document.querySelectorAll('.category-btn').forEach(btn => btn.classList.remove('selected'));
                document.getElementById('customCategory').value = '';
            }
            
            document.getElementById('btnPrev').disabled = index === 0;
            document.getElementById('btnNext').disabled = index === allComments.length - 1;
            
            currentIndex = index;
        }
        
        function skipComment() {
            reviewedComments[currentIndex] = { status: 'skipped' };
            saveProgress();
            updateProgress();
            moveToNext();
        }
        
        function keepComment() {
            selectedCategory = null;
            document.getElementById('categorySection').classList.add('active');
            document.querySelectorAll('.category-btn').forEach(btn => btn.classList.remove('selected'));
            document.getElementById('customCategory').value = '';
        }
        
        function submitCategorization() {
            const customCat = document.getElementById('customCategory').value.trim();
            const category = selectedCategory || customCat;
            
            if (!category) {
                alert('Please select or enter a category!');
                return;
            }
            
            reviewedComments[currentIndex] = { 
                status: 'kept',
                category: category,
                comment: allComments[currentIndex]
            };
            
            saveProgress();
            updateProgress();
            document.getElementById('categorySection').classList.remove('active');
            moveToNext();
        }
        
        function moveToNext() {
            let nextIndex = currentIndex + 1;
            while (nextIndex < allComments.length && reviewedComments[nextIndex]) {
                nextIndex++;
            }
            
            if (nextIndex >= allComments.length) {
                showCompletion();
            } else {
                showComment(nextIndex);
            }
        }
        
        function previousComment() {
            if (currentIndex > 0) {
                showComment(currentIndex - 1);
            }
        }
        
        function nextComment() {
            if (currentIndex < allComments.length - 1) {
                showComment(currentIndex + 1);
            }
        }
        
        function updateProgress() {
            const reviewed = reviewedComments.filter(r => r).length;
            const kept = reviewedComments.filter(r => r && r.status === 'kept').length;
            const skipped = reviewedComments.filter(r => r && r.status === 'skipped').length;
            const remaining = allComments.length - reviewed;
            const percentage = Math.round((reviewed / allComments.length) * 100);
            
            document.getElementById('progressFill').style.width = percentage + '%';
            document.getElementById('progressFill').textContent = percentage + '%';
            document.getElementById('reviewedCount').textContent = reviewed;
            document.getElementById('keptCount').textContent = kept;
            document.getElementById('skippedCount').textContent = skipped;
            document.getElementById('remainingCount').textContent = remaining;
        }
        
        function showCompletion() {
            document.getElementById('reviewArea').style.display = 'none';
            document.getElementById('completionScreen').classList.add('active');
            
            const kept = reviewedComments.filter(r => r && r.status === 'kept').length;
            document.getElementById('totalReviewed').textContent = allComments.length;
            document.getElementById('finalKeptCount').textContent = kept;
        }
        
        function saveProgress() {
            localStorage.setItem('commentReviewProgress', JSON.stringify({
                reviewedComments: reviewedComments,
                currentIndex: currentIndex
            }));
        }
        
        function loadProgress() {
            const saved = localStorage.getItem('commentReviewProgress');
            if (saved) {
                const data = JSON.parse(saved);
                reviewedComments = data.reviewedComments || [];
                currentIndex = data.currentIndex || 0;
            }
        }
        
        function restartReview() {
            if (confirm('This will clear your progress. Are you sure?')) {
                localStorage.removeItem('commentReviewProgress');
                reviewedComments = [];
                currentIndex = 0;
                document.getElementById('reviewArea').style.display = 'block';
                document.getElementById('completionScreen').classList.remove('active');
                updateProgress();
                showComment(0);
            }
        }
        
        function downloadChecklist() {
            const kept = reviewedComments.filter(r => r && r.status === 'kept');
            
            const byCategory = {};
            kept.forEach(item => {
                const cat = item.category || 'Uncategorized';
                if (!byCategory[cat]) {
                    byCategory[cat] = [];
                }
                byCategory[cat].push(item.comment);
            });
            
            let markdown = `# Code Review Checklist Guide\\n\\n`;
            markdown += `Generated on: ${new Date().toLocaleDateString()}\\n\\n`;
            markdown += `Total items: ${kept.length}\\n\\n`;
            markdown += `---\\n\\n`;
            
            Object.keys(byCategory).sort().forEach(category => {
                markdown += `## ${category}\\n\\n`;
                byCategory[category].forEach((comment, idx) => {
                    markdown += `### ${idx + 1}. From ${comment.pr_number}\\n\\n`;
                    markdown += `**Author:** ${comment.author}\\n\\n`;
                    markdown += `**Date:** ${comment.date}\\n\\n`;
                    markdown += `**Comment:**\\n\\n${comment.body_text}\\n\\n`;
                    markdown += `[View in GitHub](${comment.github_url || comment.pr_url})\\n\\n`;
                    markdown += `---\\n\\n`;
                });
            });
            
            const blob = new Blob([markdown], { type: 'text/markdown' });
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = 'code-review-checklist-guide.md';
            a.click();
            URL.revokeObjectURL(url);
        }
        
        document.addEventListener('click', (e) => {
            if (e.target.classList.contains('category-btn')) {
                document.querySelectorAll('.category-btn').forEach(btn => {
                    btn.classList.remove('selected');
                });
                e.target.classList.add('selected');
                selectedCategory = e.target.dataset.category;
                document.getElementById('customCategory').value = '';
            }
        });
        
        document.addEventListener('keydown', (e) => {
            if (e.target.tagName === 'INPUT') return;
            
            if (e.key === 'ArrowLeft') {
                previousComment();
            } else if (e.key === 'ArrowRight') {
                nextComment();
            } else if (e.key === 's' || e.key === 'S') {
                skipComment();
            } else if (e.key === 'k' || e.key === 'K') {
                keepComment();
            }
        });
        
        init();
    </script>
</body>
</html>
'''

output_file = 'review_interface.html'
with open(output_file, 'w', encoding='utf-8') as f:
    f.write(html_template)

print(f"\n✅ Interactive review interface generated!")
print(f"   Saved to: {output_file}")
print(f"   Total comments loaded: {len(comments)}")
print(f"\nOpen {output_file} in your browser to start reviewing!")

