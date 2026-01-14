// Timeline button functionality
document.querySelectorAll('.btn').forEach(btn => {
  if (btn.textContent.includes('Timeline')) {
    btn.addEventListener('click', () => {
      alert('Timeline + Map view coming soon 🚀');
    });
  }
});

// Smooth scroll on page load
window.addEventListener('load', () => {
  document.querySelector('.main-content').classList.add('fade-in');
});

// Add active state to current page nav link
document.addEventListener('DOMContentLoaded', () => {
  const currentLocation = location.pathname;
  const navLinks = document.querySelectorAll('.sidebar nav a');

  navLinks.forEach(link => {
    const href = link.getAttribute('href');
    if (currentLocation.includes(href)) {
      link.style.background = 'rgba(0, 198, 255, 0.3)';
      link.style.borderLeft = '3px solid #00c6ff';
    }
  });
});

// Form validation
const forms = document.querySelectorAll('form');
forms.forEach(form => {
  form.addEventListener('submit', (e) => {
    const inputs = form.querySelectorAll('input[type="text"], input[type="password"], textarea');
    let isValid = true;

    inputs.forEach(input => {
      if (!input.value.trim()) {
        isValid = false;
        input.style.borderColor = '#e74c3c';
      } else {
        input.style.borderColor = 'rgba(255, 255, 255, 0.2)';
      }
    });

    if (!isValid) {
      e.preventDefault();
      alert('Please fill in all fields');
    }
  });
});

// Add visual feedback on button click
document.querySelectorAll('button').forEach(btn => {
  btn.addEventListener('click', function() {
    this.style.transform = 'scale(0.98)';
    setTimeout(() => {
      this.style.transform = '';
    }, 100);
  });
});
