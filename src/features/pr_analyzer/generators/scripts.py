"""PR Analyzer JavaScript for interactive dashboard."""

JAVASCRIPT = """
<script>
let allPRsData = {{ prs_data_json|safe }};

function openModal(prNumber) {
    const modal = document.getElementById('prModal');
    const prData = allPRsData.find(pr => pr.number === prNumber);
    if (!prData) return;
    document.getElementById('modalPRNumber').textContent = prNumber;
    document.getElementById('modalPRTitle').textContent = prData.title;
    document.getElementById('modalOriginal').textContent = prData.original;
    document.getElementById('modalValid').textContent = prData.valid;
    modal.style.display = 'block';
}

function closeModal() {
    document.getElementById('prModal').style.display = 'none';
}

window.onclick = function(event) {
    if (event.target === document.getElementById('prModal')) {
        closeModal();
    }
}
</script>
"""
