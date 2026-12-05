// Save the user's theme preference so it stays the same after refresh.
document.addEventListener('DOMContentLoaded', function () {
    const themeButton = document.getElementById('theme-toggle');
    const guideButton = document.getElementById('guide-toggle');
    const guide = document.getElementById('guide');

    if (localStorage.getItem('portfolio-theme') === 'dark') {
        document.body.classList.add('dark');
    }

    if (themeButton) {
        themeButton.addEventListener('click', function () {
            document.body.classList.toggle('dark');
            const dark = document.body.classList.contains('dark');
            localStorage.setItem('portfolio-theme', dark ? 'dark' : 'light');
        });
    }

    // The help guide can be hidden without affecting any portfolio data.
    if (guideButton && guide) {
        if (localStorage.getItem('portfolio-guide-hidden') === 'yes') {
            guide.hidden = true;
            guideButton.textContent = 'Show guide';
            guideButton.setAttribute('aria-expanded', 'false');
        }
        guideButton.addEventListener('click', function () {
            guide.hidden = !guide.hidden;
            guideButton.textContent = guide.hidden ? 'Show guide' : 'Hide guide';
            guideButton.setAttribute('aria-expanded', String(!guide.hidden));
            localStorage.setItem('portfolio-guide-hidden', guide.hidden ? 'yes' : 'no');
        });
    }

    // The user must confirm before removing any saved holding.
    document.querySelectorAll('.delete-form').forEach(function (form) {
        form.addEventListener('submit', function (event) {
            const ticker = form.dataset.ticker || 'this holding';
            if (!confirm('Remove ' + ticker + '? Its saved information will be permanently deleted and must be reentered.')) {
                event.preventDefault();
            }
        });
    });
});
