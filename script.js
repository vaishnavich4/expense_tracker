// ===== Search Table Function =====
function searchTable() {
    const input = document.getElementById('searchInput').value.toLowerCase();
    const rows = document.querySelectorAll('#expenseTable tbody tr');
    rows.forEach(row => {
        const text = row.innerText.toLowerCase();
        row.style.display = text.includes(input) ? '' : 'none';
    });
}

// ===== Confirm Delete =====
function confirmDelete() {
    return confirm('Are you sure you want to delete this expense?');
}

// ===== Auto Hide Alerts =====
window.onload = function () {
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.style.transition = 'opacity 1s';
            alert.style.opacity = '0';
            setTimeout(() => alert.remove(), 1000);
        }, 3000);
    });
};

// ===== Set Today's Date as Default =====
const dateInput = document.querySelector('input[type="date"]');
if (dateInput) {
    const today = new Date().toISOString().split('T')[0];
    dateInput.value = today;
}

// ===== Highlight Active Navbar Link =====
const currentPath = window.location.pathname;
const navLinks = document.querySelectorAll('.navbar-links a');
navLinks.forEach(link => {
    if (link.getAttribute('href') === currentPath) {
        link.style.background = 'rgba(255,255,255,0.3)';
        link.style.fontWeight = '700';
    }
});