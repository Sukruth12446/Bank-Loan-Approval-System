// Form validation and real-time feedback
document.addEventListener('DOMContentLoaded', function() {
    // Add loading state to forms
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            const submitBtn = form.querySelector('button[type="submit"]');
            if (submitBtn) {
                submitBtn.disabled = true;
                submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Processing...';
            }
        });
    });

    // Real-time validation for numeric inputs
    const numberInputs = document.querySelectorAll('input[type="number"]');
    numberInputs.forEach(input => {
        input.addEventListener('input', function() {
            if (this.value < 0) this.value = 0;
            if (this.hasAttribute('max') && this.value > this.max) this.value = this.max;
        });
    });

    // Credit score validation (300-850)
    const creditScore = document.querySelector('input[name="credit_score"]');
    if (creditScore) {
        creditScore.addEventListener('input', function() {
            let value = parseInt(this.value);
            if (value < 300) this.value = 300;
            if (value > 850) this.value = 850;
        });
    }

    // Age validation (18-100)
    const age = document.querySelector('input[name="age"]');
    if (age) {
        age.addEventListener('input', function() {
            let value = parseInt(this.value);
            if (value < 18) this.value = 18;
            if (value > 100) this.value = 100;
        });
    }

    // Add tooltips to form fields
    const formGroups = document.querySelectorAll('.form-group');
    formGroups.forEach(group => {
        const input = group.querySelector('input, select');
        if (input) {
            input.setAttribute('data-tooltip', getTooltipText(input.name));
        }
    });
});

function getTooltipText(fieldName) {
    const tooltips = {
        'age': 'Age should be between 18 and 100 years',
        'annual_income': 'Your total yearly income before taxes',
        'loan_amount': 'Amount you wish to borrow',
        'credit_score': 'Your credit score (300-850)',
        'num_dependents': 'Number of people financially dependent on you',
        'existing_loans_count': 'Number of active loans you currently have'
    };
    return tooltips[fieldName] || '';
}

// Function to format currency
function formatCurrency(amount) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD',
        minimumFractionDigits: 0,
        maximumFractionDigits: 0
    }).format(amount);
}

// Function to display alerts
function showAlert(message, type = 'info') {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    document.querySelector('.container').prepend(alertDiv);

    setTimeout(() => {
        alertDiv.remove();
    }, 5000);
}

// Export functionality for dashboard
function exportData() {
    const tables = document.querySelectorAll('.table');
    let csvContent = "data:text/csv;charset=utf-8,";

    tables.forEach(table => {
        const rows = table.querySelectorAll('tr');
        rows.forEach(row => {
            const cols = row.querySelectorAll('td, th');
            const rowArray = Array.from(cols).map(col => col.innerText);
            csvContent += rowArray.join(",") + "\n";
        });
    });

    const encodedUri = encodeURI(csvContent);
    const link = document.createElement("a");
    link.setAttribute("href", encodedUri);
    link.setAttribute("download", "loan_data_export.csv");
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
}

// Add refresh button for charts
function refreshCharts() {
    location.reload();
}