document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('generator-form');
    const generateBtn = document.getElementById('generate-btn');
    const resultsSection = document.getElementById('results');
    const loader = document.getElementById('loader');

    form.addEventListener('submit', async (e) => {
        e.preventDefault();

        // Show loader, hide results
        loader.classList.remove('hidden');
        resultsSection.classList.add('hidden');
        generateBtn.disabled = true;
        generateBtn.style.opacity = '0.7';

        const formData = new FormData(form);

        try {
            const response = await fetch('/generate', {
                method: 'POST',
                body: formData
            });

            if (!response.ok) {
                throw new Error('Failed to generate posts');
            }

            const data = await response.json();

            // Populate results
            document.getElementById('result-tagline').textContent = data.tagline;
            document.getElementById('result-linkedin').textContent = data.linkedin;
            document.getElementById('result-twitter').textContent = data.twitter;
            document.getElementById('result-instagram').textContent = data.instagram;

            // Show results
            loader.classList.add('hidden');
            resultsSection.classList.remove('hidden');
            
            // Scroll to results
            resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });

        } catch (error) {
            console.error('Error:', error);
            alert('Something went wrong. Please check your API key and try again.');
            loader.classList.add('hidden');
        } finally {
            generateBtn.disabled = false;
            generateBtn.style.opacity = '1';
        }
    });

    // Copy to clipboard functionality
    document.querySelectorAll('.copy-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            const targetId = btn.getAttribute('data-target');
            const content = document.getElementById(targetId).textContent;
            
            navigator.clipboard.writeText(content).then(() => {
                const originalIcon = btn.innerHTML;
                btn.innerHTML = '<i class="fas fa-check"></i>';
                btn.style.color = '#10b981';
                
                setTimeout(() => {
                    btn.innerHTML = originalIcon;
                    btn.style.color = '';
                }, 2000);
            });
        });
    });
});
